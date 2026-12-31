"""Read-only CI security checks. No raw scanner output or secret values are printed."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FINDINGS = 3
UNAVAILABLE = 2


class ScanUnavailable(Exception):
    """A scanner could not give a reliable result."""


def run(command, cwd: Path, report: Path | None = None, timeout=240):
    # Scanner output may include sensitive data; never print stderr or raw reports.
    try:
        with (report.open("wb") if report else open(os.devnull, "wb")) as out:
            return subprocess.run(command, cwd=cwd, stdout=out, stderr=subprocess.DEVNULL,
                                  timeout=timeout, check=False).returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ScanUnavailable(type(exc).__name__) from None


def load_report(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ScanUnavailable("missing or malformed JSON report") from None


def tracked_files():
    try:
        raw = subprocess.check_output(["git", "ls-files", "-z"], stderr=subprocess.DEVNULL)
        return sorted(Path(p) for p in os.fsdecode(raw).split("\0") if p)
    except (OSError, subprocess.CalledProcessError):
        raise ScanUnavailable("cannot list tracked files") from None


def safe_json(value):
    return json.dumps(value, ensure_ascii=True)


def summarize_secrets(report, code):
    if not isinstance(report, list) or code not in (0, 23):
        raise ScanUnavailable("unexpected secret scanner result")
    if (code == 23) != bool(report):
        raise ScanUnavailable("secret scanner status/report mismatch")
    for finding in report:
        # Explicitly ignore Secret, Match, Line, commit messages, author details.
        print("Potential secret:", safe_json({"rule": finding.get("RuleID"),
                                              "file": finding.get("File"),
                                              "line": finding.get("StartLine"),
                                              "commit": finding.get("Commit")}))
    print(f"Potential secret findings: {len(report)} (values redacted)")
    return bool(report)


def scan_secrets(binary, work):
    # A shallow clone cannot attest to full-history coverage.
    try:
        if subprocess.check_output(["git","rev-parse","--is-shallow-repository"],
                                   stderr=subprocess.DEVNULL).strip() != b"false":
            raise ScanUnavailable("full Git history was not available")
    except (OSError, subprocess.CalledProcessError):
        raise ScanUnavailable("Git history unavailable") from None
    findings = False
    for mode, extra in (("git", ["--log-opts=--all"]), ("dir", [])):
        print("Scanning", mode, "(all Git history / checkout including archives)")
        report = work / f"gitleaks-{mode}.json"
        code = run([str(binary), mode, "--redact=100", "--exit-code", "23",
                    "--no-banner", "--log-level", "error", "--max-archive-depth", "1",
                    "--ignore-gitleaks-allow", "--report-format", "json",
                    "--report-path", str(report), *extra, "."], Path.cwd())
        findings |= summarize_secrets(load_report(report), code)
    return findings


def summarize_npm(report, code):
    counts = report.get("metadata", {}).get("vulnerabilities") if isinstance(report, dict) else None
    rows = report.get("vulnerabilities") if isinstance(report, dict) else None
    if not isinstance(counts, dict) or not isinstance(rows, dict) or report.get("error") or code not in (0, 1):
        raise ScanUnavailable("npm advisory service/report unavailable")
    levels = ("info", "low", "moderate", "high", "critical")
    if any(not isinstance(counts.get(k), int) or counts[k] < 0 for k in levels):
        raise ScanUnavailable("invalid npm advisory counts")
    severe = counts["high"] + counts["critical"]
    if (code == 1) != (severe > 0):
        raise ScanUnavailable("npm audit status/report mismatch")
    print("Affected dependency entries (including meta-vulnerabilities):", safe_json(counts))
    for name, row in sorted(rows.items()):
        if row.get("severity") in ("high", "critical"):
            ids = [v.get("source") for v in row.get("via", []) if isinstance(v, dict)]
            fixes = row.get("fixAvailable")
            if isinstance(fixes, dict):
                fixes = {k: fixes.get(k) for k in ("name", "version", "isSemVerMajor")}
            print("High/critical:", safe_json({"package": name, "severity": row["severity"],
                                               "direct": row.get("isDirect"), "advisory_ids": ids,
                                               "fix_available": fixes}))
    return severe > 0, bool(rows)


def scan_npm(work, strict):
    paths = [p for p in tracked_files() if p.name == "package-lock.json"]
    if not paths:
        raise ScanUnavailable("no tracked npm lockfile")
    severe = findings = False
    for i, path in enumerate(paths):
        for scope, flags in (("all", []), ("runtime", ["--omit=dev"])):
            print("npm dependency inventory:", safe_json(str(path)), scope)
            report = work / f"npm-{i}-{scope}.json"
            code = run(["npm", "audit", "--package-lock-only", "--ignore-scripts", "--json",
                        "--audit-level=high", "--registry=https://registry.npmjs.org", *flags],
                       path.parent, report)
            high, any_finding = summarize_npm(load_report(report), code)
            severe |= high
            findings |= any_finding
    if findings:
        print("::warning::Known npm dependency advisories require human review; this is not an exploitation finding.")
    return severe if strict else False


def summarize_python(report, code):
    deps = report.get("dependencies") if isinstance(report, dict) else None
    if not isinstance(deps, list) or not deps or code not in (0, 1):
        raise ScanUnavailable("Python advisory service/report unavailable")
    if any(not isinstance(d.get("vulns"), list) or d.get("skip_reason") for d in deps):
        raise ScanUnavailable("Python audit skipped dependencies")
    rows = [(d, v) for d in deps for v in d["vulns"]]
    if (code == 1) != bool(rows):
        raise ScanUnavailable("Python audit status/report mismatch")
    print("Resolved Python distributions:", len(deps), "advisories:", len(rows))
    for d, v in rows:
        print("Python advisory:", safe_json({"package": d.get("name"), "version": d.get("version"),
                                            "id": v.get("id"), "fix_versions": v.get("fix_versions")}))
    return bool(rows)


def scan_python(pip_audit, work):
    paths = [p for p in tracked_files() if p.parts[0] == "guides" and p.name == "requirements.txt"]
    if not paths:
        raise ScanUnavailable("no pinned guide requirements files")
    groups = {}
    for path in paths:
        try:
            lines = [line.strip() for line in path.read_text().splitlines()
                     if line.strip() and not line.strip().startswith("#")]
        except OSError:
            raise ScanUnavailable("cannot read pinned requirements") from None
        if not lines or any(not re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.!+-]+", line)
                            for line in lines):
            raise ScanUnavailable("guide requirements must use plain name==version pins; no URLs or executable sources")
        groups.setdefault(tuple(sorted(lines)), []).append(str(path))
    findings = False
    for i, (lines, paths) in enumerate(groups.items()):
        print("Resolving matching pinned requirements:", safe_json(paths))
        target = work / f"deps-{i}"
        # Resolve wheel-only from PyPI, do not import lesson code or execute source-build hooks.
        requirements = work / f"req-{i}.txt"
        requirements.write_text("\n".join(lines) + "\n")
        code = run([sys.executable, "-m", "pip", "--isolated", "install", "--no-input",
                    "--disable-pip-version-check", "--only-binary=:all:",
                    "--index-url", "https://pypi.org/simple", "--target", str(target),
                    "-r", str(requirements)], Path.cwd(), timeout=240)
        if code:
            raise ScanUnavailable("pinned wheel-only dependency resolution failed")
        report = work / f"pip-audit-{i}.json"
        code = run([str(pip_audit), "--strict", "--path", str(target), "--cache-dir",
                    str(work / "cache"), "--format", "json", "--output", str(report),
                    "--progress-spinner", "off"], Path.cwd())
        findings |= summarize_python(load_report(report), code)
    return findings


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["secrets", "npm", "python"])
    p.add_argument("--tool", type=Path)
    p.add_argument("--strict", action="store_true", help="Fail on high/critical npm findings")
    args = p.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="dv-security-") as tmp:
            work = Path(tmp)
            if args.mode in ("secrets", "python") and not args.tool:
                raise ScanUnavailable("required scanner path missing")
            if args.mode == "secrets":
                findings = scan_secrets(args.tool.resolve(), work)
            elif args.mode == "npm":
                findings = scan_npm(work, args.strict)
            else:
                findings = scan_python(args.tool.resolve(), work)
    except ScanUnavailable as exc:
        print("::error::Security scan inconclusive:", str(exc))
        return UNAVAILABLE
    except (AttributeError, KeyError, TypeError, ValueError):
        print("::error::Security scan inconclusive: invalid report structure")
        return UNAVAILABLE
    if findings:
        print("::error::Security findings require review; no automatic changes made.")
        return FINDINGS
    print("Security check completed. Review any report-only advisory warnings above.")
    return 0


if __name__ == "__main__":
    sys.exit(main())


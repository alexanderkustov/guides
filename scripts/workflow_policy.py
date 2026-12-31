"""Check explicit read-only defaults, narrowly approved writes and immutable action refs."""
import argparse
import re
from pathlib import Path
import yaml

SHA = re.compile(r"[\w.-]+/[\w.-]+(?:/[\w./-]+)?@[a-fA-F0-9]{40}\Z")
DIGEST = re.compile(r"docker://[^\s@]+@sha256:[a-fA-F0-9]{64}\Z")
WRITE_EXCEPTIONS = {("guides", ".github/workflows/codeql.yml", "analyze"): {"security-events"}}
MCP_FILES = ("guides/09-first-mcp-connector/requirements.txt", "guides/12-local-personal-admin-capstone/requirements.txt")

class UniqueLoader(yaml.BaseLoader):
    """Avoid YAML 1.1 converting GitHub's 'on' key to boolean."""

def mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in result or key == "<<":
            raise ValueError("Duplicate, non-scalar, or merge key")
        result[key] = loader.construct_object(value_node)
    return result

UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)

def load_yaml(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)

def permissions(value, allowed):
    if not isinstance(value, dict):
        return ["permissions must be an explicit mapping (use {} for none)"]
    errors = []
    for scope, level in value.items():
        if level not in ("read", "none", "write"):
            errors.append(f"invalid permission level for {scope}")
        elif level == "write" and scope not in allowed:
            errors.append(f"write permission not approved for {scope}")
    if allowed and {s for s, v in value.items() if v == "write"} != allowed:
        errors.append("approved write exception must match exactly")
    return errors

def action_ref(value):
    if not isinstance(value, str):
        return False
    if value.startswith(("./.github/actions/", "./.github/workflows/")):
        return bool(re.fullmatch(r"\./[A-Za-z0-9_./-]+", value)) and ".." not in value.split("/")
    return bool(SHA.fullmatch(value) or DIGEST.fullmatch(value))

def use_errors(value, label):
    return [] if action_ref(value) else [f"{label}: uses must be a local path, full commit SHA, or image digest"]

def lint_workflow(data, repo, path):
    if not isinstance(data, dict):
        return ["workflow must be a mapping"]
    errors = ["workflow: " + e for e in permissions(data.get("permissions"), set())]
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        return errors + ["jobs must be a non-empty mapping"]
    events = data.get("on", [])
    for job_id, job in jobs.items():
        label = f"job {job_id}"
        if not isinstance(job, dict):
            errors.append(label + ": must be a mapping")
            continue
        allowed = WRITE_EXCEPTIONS.get((repo, path, job_id), set())
        if "permissions" in job or allowed:
            errors.extend(f"{label}: {e}" for e in permissions(job.get("permissions"), allowed))
        if allowed and "pull_request_target" in events:
            errors.append(label + ": write-enabled job cannot use pull_request_target")
        if "uses" in job:
            errors.extend(use_errors(job["uses"], label))
        steps = job.get("steps", [])
        if not isinstance(steps, list):
            errors.append(label + ": steps must be a sequence")
            continue
        for i, step in enumerate(steps, 1):
            if isinstance(step, dict) and "uses" in step:
                errors.extend(use_errors(step["uses"], f"{label} step {i}"))
            elif not isinstance(step, dict):
                errors.append(f"{label} step {i}: must be a mapping")
    return errors

def lint_repository(root, repo):
    workflows = sorted(p for p in (root / ".github/workflows").glob("*") if p.suffix in (".yml", ".yaml"))
    if not workflows:
        return ["no workflows found"]
    errors = []
    for path in workflows:
        rel = path.relative_to(root).as_posix()
        try:
            errors.extend(f"{rel}: {e}" for e in lint_workflow(load_yaml(path), repo, rel))
        except (OSError, ValueError, yaml.YAMLError, TypeError) as exc:
            errors.append(f"{rel}: unable to parse ({type(exc).__name__})")
    # Local composite actions may themselves invoke remote actions.
    for paths in (root.glob(".github/**/action.yml"), root.glob(".github/**/action.yaml"), (root / "action.yml", root / "action.yaml")):
        for path in sorted(paths):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            try:
                data = load_yaml(path)
                runs = data.get("runs", {}) if isinstance(data, dict) else {}
                if isinstance(runs, dict) and runs.get("using") == "composite":
                    steps = runs.get("steps")
                    if not isinstance(steps, list):
                        errors.append(f"{rel}: composite steps must be a list")
                    else:
                        for i, step in enumerate(steps, 1):
                            if isinstance(step, dict) and "uses" in step:
                                errors.extend(f"{rel}: {e}" for e in use_errors(step["uses"], f"step {i}"))
            except (OSError, ValueError, yaml.YAMLError, TypeError) as exc:
                errors.append(f"{rel}: unable to parse ({type(exc).__name__})")
    if repo == "guides":
        try:
            pins = [(root / p).read_text(encoding="utf-8").strip() for p in MCP_FILES]
            if pins[0] != pins[1] or not re.fullmatch(r"mcp==\d+(?:\.\d+)+", pins[0]):
                errors.append("MCP requirements must retain identical exact pins across guides 09 and 12")
        except OSError:
            errors.append("MCP requirements files missing")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, choices=("guides", "website"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = lint_repository(args.root, args.repo)
    if errors:
        print("\n".join(errors))
        return 1
    print("Workflow policy passed: explicit read-only defaults, reviewed writes, immutable action references.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

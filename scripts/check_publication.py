"""Fail closed on missing public lesson source, stale copies and source links."""
import argparse, json, re, sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

def check(root, website=None):
    root = Path(root).resolve()
    cat = json.loads((root / "guides/catalogue.json").read_text())
    errors = []
    guides = cat["guides"]
    ids = [x["id"] for x in guides]
    if ids != [id for p in cat["learning_paths"] for id in p["guide_ids"]] or len(set(ids)) != len(ids):
        errors.append("catalogue path order or IDs")
    if website is not None:
        website = Path(website).resolve()
        other = json.loads((website / "public/guides/catalogue.json").read_text())
        if cat != other: errors.append("catalogues differ")
    for g in guides:
        folder = root / "guides" / g["slug"]
        readme = folder / "README.md"
        if not readme.is_file():
            errors.append(f"{g['id']}: missing {readme.relative_to(root)}")
            continue
        m = readme.read_text()
        if f"Canonical guide: {g['url']} · Public source: {g['source']}" not in m:
            errors.append(f"{g['id']}: source metadata mismatch")
        if "github.com/alexanderkustov/digitalveil.co.uk/tree/" in m or "github.com/alexanderkustov/digitalveil.co.uk/blob/" in m:
            errors.append(f"{g['id']}: stale repository link")
        if f"Lesson {g['lesson_number']} of {g['lesson_count']}" not in m:
            errors.append(f"{g['id']}: lesson order differs")
        if website and m.strip() != (website / "public/guides" / (g["slug"] + ".md")).read_text().strip():
            errors.append(f"{g['id']}: Markdown differs from website")
        for raw in re.findall(r"\]\(([^)\s]+)\)", m):
            u = urlsplit(raw)
            if u.netloc == "github.com" and u.path.startswith("/alexanderkustov/guides/blob/master/"):
                rel = unquote(u.path.split("/blob/master/",1)[1])
            elif u.netloc == "digitalveil.co.uk" and re.match(r"/guides/[\w-]+/[^/]+\.(py|txt|json|zip|md|css|js|mjs|png|pdf)$",u.path):
                rel = unquote(u.path.lstrip("/"))
            else: continue
            target = root / rel
            if not target.exists(): errors.append(f"{g['id']}: missing source asset {rel}")
    return errors

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--website", type=Path)
    args=p.parse_args()
    errors=check(Path(__file__).resolve().parents[1], args.website)
    if errors:
        print("\n".join(sorted(set(errors))),file=sys.stderr)
        sys.exit(1)
    print("Public source and catalogue verified.")

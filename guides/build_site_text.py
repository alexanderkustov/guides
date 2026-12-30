#!/usr/bin/env python3
"""Generate static Markdown and llms.txt mirrors from the canonical guide repo.

From the public source checkout: python3 guides/build_site_text.py /path/to/site/public
The catalogue and README.md files in guides/ are the source of truth.
"""
from pathlib import Path
from urllib.parse import quote
import argparse, json, re

ROOT = Path(__file__).resolve().parent
BASE = "https://digitalveil.co.uk"
REPO = "https://github.com/alexanderkustov/digitalveil.co.uk"
OFFER = (
    "Digital Veil publishes free, practical, local-first AI engineering guides. "
    "Build useful systems on your own hardware with transparent code, reproducible examples "
    "and no mandatory AI subscription. For guided help, email info@digitalveil.co.uk "
    "to enquire about a 30-minute remote mentoring call; price and availability are agreed "
    "before any booking. No scheduled paid course cohorts or new studio client projects "
    "are currently offered."
)

def mirror_text(guide, source, path, by_id):
    """Preserve prose and code; resolve source relative Markdown links on the public site."""
    prefix = REPO + "/blob/master/guides/" + guide["slug"] + "/"
    def link(match):
        label, href = match.groups()
        if href.startswith(("https://", "http://", "mailto:", "#")):
            return match.group(0)
        if href.startswith("../") and href.endswith("/README.md"):
            sibling = href[3:].split("/")[0]
            return f"[{label}]({BASE}/guides/{quote(sibling)}/)"
        return f"[{label}]({prefix}{quote(href, safe='/#?=&')})"
    parts = re.split(r"(^```.*?^```\s*$)", source, flags=re.MULTILINE | re.DOTALL)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", link, parts[i])
    body = "".join(parts).rstrip()
    metadata = (
        f"\n\nMaintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. "
        f"Published {guide['published']} · Updated {guide['updated']} · Edition {guide['version']}.\n\n"
        f"Canonical guide: {guide['url']} · Public source: {guide['source']}\n\n"
        f"Learning path: [{path['title']}]({BASE}/guides/#track-{path['id']}) · "
        f"Lesson {guide['lesson_number']} of {guide['lesson_count']} · Permanent guide ID {guide['id']}.\n\n"
        f"Requirements: {guide['requirements']}\n"
    )
    prereqs = [by_id[x] for x in guide["recommended_prerequisite_guide_ids"]]
    if prereqs:
        metadata += "\nRecommended preparation: " + ", ".join(f"[{g['title']}]({g['url']})" for g in prereqs) + ".\n"
    neighbours = []
    for label, key in (("Previous lesson", "previous_guide_id"), ("Next lesson", "next_guide_id")):
        if guide[key]:
            other=by_id[guide[key]]
            neighbours.append(f"{label}: [{other['title']}]({other['url']})")
    if neighbours:
        metadata += "\n" + " · ".join(neighbours) + "\n"
    lines = body.splitlines(keepends=True)
    if not lines or not lines[0].startswith("# "):
        raise ValueError(f"Missing H1 in {guide['slug']}")
    return lines[0].rstrip() + metadata + "\n" + "".join(lines[1:]).lstrip() + "\n"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path, help="Site's public directory")
    args=parser.parse_args()
    catalogue=json.loads((ROOT/"catalogue.json").read_text())
    by_id={g["id"]:g for g in catalogue["guides"]}
    paths=catalogue["learning_paths"]
    ids=[gid for path in paths for gid in path["guide_ids"]]
    published={g["id"] for g in catalogue["guides"] if g["status"]=="published"}
    if len(ids)!=len(set(ids)) or set(ids)!=published:
        raise ValueError("Every published guide must appear exactly once in a learning path.")
    for path in paths:
        for i,gid in enumerate(path["guide_ids"]):
            g=by_id[gid]
            if g["track"]!=path["id"] or g["lesson_number"]!=i+1 or g["lesson_count"]!=len(path["guide_ids"]):
                raise ValueError("Inconsistent lesson position for "+gid)
            if g["previous_guide_id"]!=(path["guide_ids"][i-1] if i else None) or g["next_guide_id"]!=(path["guide_ids"][i+1] if i+1<len(path["guide_ids"]) else None):
                raise ValueError("Inconsistent lesson links for "+gid)
    guides=[by_id[gid] for gid in ids]
    output_dir=args.public/"guides"
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir/"catalogue.json").write_text(json.dumps(catalogue,indent=2,ensure_ascii=False)+"\n")
    intro=f"# Digital Veil\n\n> {OFFER}\n\nMaintained by Alexander Kustov. Handbook updated {catalogue['updated']}; edition {catalogue['version']}.\n\n"
    llms=intro+"## Start here\n\n"
    llms+=f"- [Handbook and learning path]({BASE}/guides/): Free guides from AI fluency to building and evaluating local agents and training a first language model.\n"
    llms+=f"- [Courses and mentoring]({BASE}/courses): Current learning offer and mentoring enquiry.\n"
    llms+=f"- [Contact]({BASE}/contact): Email enquiries; availability and pricing confirmed by agreement.\n"
    llms+=f"- [Public source repository]({REPO}): Code, original guide Markdown, tests and curriculum.\n"
    llms+=f"- [Machine-readable catalogue]({BASE}/guides/catalogue.json): Titles, summaries, tracks, editorial metadata, and sequence.\n"
    llms+=f"- [Complete guide text]({BASE}/llms-full.txt): All published guides in one text file.\n"
    llms+=f"- [Privacy notice]({BASE}/privacy/) and [Terms]({BASE}/terms/).\n\n"
    full=intro
    statement=catalogue.get("statement")
    if statement:
        statement_source=(ROOT/"ai-for-human-flourishing"/"README.md").read_text()
        lines=statement_source.splitlines(keepends=True)
        metadata=(f"\n\nDigital Veil · Statement of principles (not a lesson) · Published {statement['published']} · "
                  f"Updated {statement['updated']} · Edition {statement['version']}.\n\n"
                  f"Canonical: {statement['url']} · Public source: {statement['source']}\n\n")
        statement_text=lines[0].rstrip()+metadata+"".join(lines[1:]).lstrip()
        (output_dir/"ai-for-human-flourishing.md").write_text(statement_text.rstrip()+"\n")
        llms+=f"## Statement of principles\n\n- [{statement['title']}]({statement['markdown_url']}): {statement['summary']} ([HTML]({statement['url']})). This is not a numbered lesson.\n\n"
        full+="## Statement of principles\n\n"+statement_text.rstrip()+"\n\n---\n\n"
    llms+="## Published guides in learning order\n\n"
    full+="## Published guides in learning order\n\n"
    for path in paths:
        llms+=f"### {path['title']}\n\n{path['summary']}\n\n"
        full+=f"## Learning path: {path['title']}\n\n{path['summary']}\n\n"
        for gid in path["guide_ids"]:
            guide=by_id[gid]
            readme=(ROOT/guide["slug"]/"README.md").read_text()
            mirror=mirror_text(guide,readme,path,by_id)
            (output_dir/(guide["slug"]+".md")).write_text(mirror)
            llms+=f"- [Lesson {guide['lesson_number']}. {guide['title']}]({guide['markdown_url']}): {guide['summary']} ([HTML]({guide['url']}), permanent ID {gid})\n"
            full+=mirror+"\n---\n\n"
        llms+="\n"
    llms+="\n## Scope and limitations\n\nGuide examples are often deliberately fictional or synthetic. Tests and measured model results are explicitly labelled in each lesson. The full curriculum also contains proposed topics, not confirmed course launches. Source examples retain their MIT licence, with separately identified third-party terms.\n"
    (args.public/"llms.txt").write_text(llms)
    (args.public/"llms-full.txt").write_text(full)

if __name__=="__main__":main()

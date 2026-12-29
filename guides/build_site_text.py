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

def mirror_text(guide, source):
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
        f"Canonical guide: {guide['url']} · Public source: {guide['source']}\n"
    )
    lines = body.splitlines(keepends=True)
    if not lines or not lines[0].startswith("# "):
        raise ValueError(f"Missing H1 in {guide['slug']}")
    return lines[0].rstrip() + metadata + "\n" + "".join(lines[1:]).lstrip() + "\n"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path, help="Site's public directory")
    args=parser.parse_args()
    catalogue=json.loads((ROOT/"catalogue.json").read_text())
    guides=sorted(catalogue["guides"], key=lambda g:int(g["id"]))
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
    llms+="## Published guides\n\n"
    full=intro+"## Published guides in numerical order\n\n"
    for guide in guides:
        if guide["status"]!="published":
            continue
        readme=(ROOT/guide["slug"]/"README.md").read_text()
        mirror=mirror_text(guide,readme)
        (output_dir/(guide["slug"]+".md")).write_text(mirror)
        llms+=f"- [{guide['id']}. {guide['title']}]({guide['markdown_url']}): {guide['summary']} ([HTML]({guide['url']}))\n"
        full+=mirror+"\n---\n\n"
    llms+="\n## Scope and limitations\n\nGuide examples are often deliberately fictional or synthetic. Tests and measured model results are explicitly labelled in each lesson. The full curriculum also contains proposed topics, not confirmed course launches. Source examples retain their MIT licence, with separately identified third-party terms.\n"
    (args.public/"llms.txt").write_text(llms)
    (args.public/"llms-full.txt").write_text(full)

if __name__=="__main__":main()

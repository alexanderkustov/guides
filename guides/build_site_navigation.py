#!/usr/bin/env python3
"""Render catalogue and lesson navigation from the canonical catalogue.json.

Run after build_site_text.py against the site's public directory:
  python3 guides/build_site_navigation.py /path/to/site/public

Preserves the guide articles and any existing interactive resources.
"""
from pathlib import Path
from html import escape
import argparse, json, re

ROOT = Path(__file__).resolve().parent
BASE = "https://digitalveil.co.uk"

def e(value): return escape(str(value), quote=True)
def pretty_date(value):
    from datetime import date
    return date.fromisoformat(value).strftime("%d %b %Y").lstrip("0")
def href(g): return "/guides/" + g["slug"] + "/"
def lesson_link(g, label=None):
    return f'<a href="{href(g)}">{e(label or g["title"])}</a>'
def title_link(path): return f'/guides/#track-{e(path["id"])}'

def render_catalogue(cat, by_id):
    paths=cat["learning_paths"]
    ordered=[by_id[gid] for p in paths for gid in p["guide_ids"]]
    tracks={t["id"]:t for t in cat["tracks"]}
    cards=[]
    groups=[]
    for i,p in enumerate(paths,1):
        gs=[by_id[gid] for gid in p["guide_ids"]]
        n=len(gs)
        cards.append(f'<div class="track-card path-overview"><p class="eyebrow">PATH {i:02d} · {n} LESSONS</p><h3>{e(p["title"])}</h3><p class="path-audience">{e(p["audience"])}</p><p>{e(p["summary"])}</p><div class="path-actions"><a class="text-link" href="{href(gs[0])}">start lesson 1 ↗</a><a class="text-link" data-path-jump href="#track-{e(p["id"])}">view all lessons ↓</a></div></div>')
        rows=[]
        for g in gs:
            position=g["lesson_number"]
            metadata=f'LESSON {position:02d} / {n:02d}'
            tools=e(g["tools"].upper()+" · "+g["format"].upper())
            rows.append(f'<a class="guide-card" href="{href(g)}" data-track="{e(p["id"])}" data-format="{e(g["format"])}" data-guide-id="{e(g["id"])}"><div class="card-meta"><span>{metadata}</span><span>{tools}</span></div><h4>{e(g["title"])}</h4><p>{e(g["summary"])}</p><p class="card-byline">Guide ID {e(g["id"])} · <time datetime="{e(g["updated"])}">{e(pretty_date(g["updated"]))}</time> · Edition {e(g["version"])}</p><span class="read-label">read lesson ↗</span></a>')
        groups.append(f'<section class="path-lessons" id="track-{e(p["id"])}" aria-labelledby="title-{e(p["id"])}" data-path-group><header class="path-heading"><p class="eyebrow">PATH {i:02d} · {n} PUBLISHED LESSONS</p><h3 id="title-{e(p["id"])}">{e(p["title"])}</h3><p>{e(p["summary"])}</p></header>{"".join(rows)}</section>')
    opt="".join(f'<option value="{e(p["id"])}">{e(p["title"])}</option>' for p in paths)
    roadmap=[]
    for p in paths:
        t=tracks[p["id"]]
        items="".join(f'<li>{e(x)}</li>' for x in t["next_topics"])
        roadmap.append(f'<div class="track-roadmap"><h3>{e(p["title"])}</h3><details><summary>Next topics (not scheduled)</summary><ol>{items}</ol></details></div>')
    future=tracks.get("local-build")
    if future:
        roadmap.append(f'<div class="track-roadmap" id="track-local-build"><h3>Future specialisation: {e(future["title"])}</h3><p>{e(future["summary"])}</p><p class="eyebrow">ROADMAP ONLY · NO GUIDES PUBLISHED YET</p><details><summary>Planned topics</summary><ul>{"".join(f"<li>{e(x)}</li>" for x in future["planned"])}</ul></details></div>')
    byline=f'Maintained by <a href="https://github.com/alexanderkustov">Alexander Kustov</a> · Digital Veil · Updated <time datetime="{e(cat["updated"])}">{e(pretty_date(cat["updated"]))}</time> · Edition {e(cat["version"])}'
    org={"@type":"Organization","name":"Digital Veil","url":BASE+"/","logo":BASE+"/og-image.png"}
    schema={"@context":"https://schema.org","@type":"CollectionPage","name":cat["title"],"url":BASE+"/guides/","description":cat["tagline"],"publisher":org,"editor":{"@type":"Person","name":"Alexander Kustov","url":"https://github.com/alexanderkustov"},"datePublished":"2026-12-29","dateModified":cat["updated"],"version":cat["version"],"inLanguage":"en-GB","mainEntity":{"@type":"ItemList","numberOfItems":len(ordered),"itemListElement":[{"@type":"ListItem","position":i,"name":g["title"],"url":g["url"]} for i,g in enumerate(ordered,1)]}}
    replacements={"SCHEMA":json.dumps(schema,ensure_ascii=False).replace("<","\\u003c"),"BYLINE":byline,"TOTAL":str(len(ordered)),"PATH_OVERVIEWS":"".join(cards),"PATH_OPTIONS":opt,"RESULT_GROUPS":"".join(groups),"ROADMAP":"".join(roadmap)}
    result=(ROOT/"catalogue_template.html").read_text()
    for key,value in replacements.items():
        result=result.replace("{{"+key+"}}",value)
    return result

def render_guide(html, g, path, by_id, paths):
    # Strip only our generated navigation on a rerun. Article content is unchanged.
    html=re.sub(r"<!-- LEARNING-PREP START -->.*?<!-- LEARNING-PREP END -->", "", html, flags=re.S)
    html=re.sub(r"<!-- LESSON-NAV START -->.*?<!-- LESSON-NAV END -->", "", html, flags=re.S)
    html,n=re.subn(r'<a class="back-link"[^>]*>[^<]*</a>',f'<a class="back-link" href="{title_link(path)}">← {e(path["title"])}</a>',html,count=1)
    if n!=1: raise ValueError("Missing path backlink in "+g["slug"])
    html,n=re.subn(r'<p class="eyebrow">[^<]*</p>',f'<p class="eyebrow">{e(path["short_title"].upper())} / LESSON {g["lesson_number"]:02d} OF {g["lesson_count"]:02d}</p>',html,count=1)
    if n!=1: raise ValueError("Missing guide eyebrow in "+g["slug"])
    prep=[by_id[x] for x in g["recommended_prerequisite_guide_ids"]]
    def prerequisite_label(x):
        prefix = next(p["short_title"]+" · " for p in paths if p["id"]==x["track"]) if x["track"]!=g["track"] else ""
        return f'{prefix}Lesson {x["lesson_number"]} — {x["title"]}'
    preparation=(" <p><strong>Recommended preparation:</strong> "+", ".join(lesson_link(x,prerequisite_label(x)) for x in prep)+".</p>") if prep else ""
    prep_html=f'<!-- LEARNING-PREP START --><div class="lesson-prep"><p><strong>Requirements:</strong> {e(g["requirements"])}</p>{preparation}</div><!-- LEARNING-PREP END -->'
    html,n=re.subn(r'(<p class="guide-byline">.*?</p>)',lambda m:m.group(1)+prep_html,html,count=1,flags=re.S)
    if n!=1: raise ValueError("Missing byline in "+g["slug"])
    prev=by_id.get(g["previous_guide_id"])
    nxt=by_id.get(g["next_guide_id"])
    def nav_item(other,label):
        return f'<a class="lesson-nav-link" href="{href(other)}"><span>{label} · LESSON {other["lesson_number"]:02d}</span><strong>{e(other["title"])}</strong></a>'
    left=nav_item(prev,"← PREVIOUS") if prev else f'<a class="lesson-nav-link" href="{title_link(path)}"><span>← OVERVIEW</span><strong>{e(path["title"])}</strong></a>'
    if nxt:
        right=nav_item(nxt,"NEXT →")
    elif path["id"]=="ai-fluency":
        p=next(x for x in paths if x["id"]=="local-agent")
        right=f'<a class="lesson-nav-link lesson-next" href="{href(by_id[p["guide_ids"][0]])}"><span>CONTINUE TO PATH 02 →</span><strong>{e(p["title"])}</strong></a>'
    else:
        right=f'<a class="lesson-nav-link lesson-next" href="/guides/#roadmap"><span>PATH ROADMAP →</span><strong>See planned lessons</strong></a>'
    navigation=f'<!-- LESSON-NAV START --><nav class="lesson-navigation" aria-label="Lesson navigation"><p class="eyebrow">{e(path["title"])} · Lesson {g["lesson_number"]} of {g["lesson_count"]}</p><div class="lesson-nav-grid">{left}{right}</div></nav><!-- LESSON-NAV END -->'
    if "</article>" not in html: raise ValueError("Missing article end "+g["slug"])
    return html.replace("</article>","</article>"+navigation,1)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public",type=Path)
    args=parser.parse_args()
    cat=json.loads((ROOT/"catalogue.json").read_text())
    by={g["id"]:g for g in cat["guides"]}
    paths=cat["learning_paths"]
    root=args.public/"guides"
    (root/"index.html").write_text(render_catalogue(cat,by))
    (root/"catalogue.js").write_text((ROOT/"catalogue.js").read_text())
    style=root/"guide.css"
    original=style.read_text()
    marker="/* Academy learning paths and lesson progression */"
    original=original.split(marker)[0].rstrip()+"\n\n"
    style.write_text(original+(ROOT/"learning-path.css").read_text())
    for p in paths:
        for gid in p["guide_ids"]:
            g=by[gid]
            file=root/g["slug"]/"index.html"
            file.write_text(render_guide(file.read_text(),g,p,by,paths))
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Review canonical guide prose for the Handbook's British English house style.

A deliberately small, exact-word vocabulary; this is not a grammar checker.
British Oxford spelling accepts -ize, but Digital Veil prefers -ise.
No files are changed, and quoted examples, URLs, code and linked titles are
deliberately left alone. Ambiguous words (practice/practise,
program/programme, meter/metre, etc.) require human editorial judgement.
"""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re

RULES = {}
def pairs(*words):
    RULES.update(word.split("/", 1) for word in words)

pairs(
    "behavior/behaviour", "behaviors/behaviours", "behavioral/behavioural",
    "color/colour", "colors/colours", "colored/coloured", "coloring/colouring",
    "colorful/colourful", "favor/favour", "favors/favours", "favored/favoured",
    "favoring/favouring", "favorite/favourite", "favorites/favourites",
    "labor/labour", "laborer/labourer", "center/centre", "centers/centres",
    "centered/centred", "centering/centring", "defense/defence",
    "defenses/defences", "offense/offence", "offenses/offences",
    "gray/grey", "humor/humour", "honor/honour", "honored/honoured",
    "neighbor/neighbour", "neighbors/neighbours", "neighborhood/neighbourhood",
    "catalog/catalogue", "catalogs/catalogues", "cataloged/catalogued",
    "cataloging/cataloguing", "modeling/modelling", "modeled/modelled",
    "modeler/modeller", "modelers/modellers", "traveling/travelling",
    "traveled/travelled", "traveler/traveller", "travelers/travellers",
    "canceled/cancelled", "canceling/cancelling", "labeled/labelled",
    "labeling/labelling", "signaled/signalled", "signaling/signalling",
    "enrollment/enrolment", "enroll/enrol", "fulfill/fulfil",
    "fulfillment/fulfilment", "skillful/skilful", "aluminum/aluminium",
    "analyze/analyse", "analyzes/analyses", "analyzed/analysed", "analyzing/analysing",
    "authorization/authorisation", "authorizations/authorisations",
    "organization/organisation", "organizations/organisations",
    "organizational/organisational", "optimization/optimisation",
    "optimizations/optimisations", "customization/customisation",
    "personalization/personalisation", "summarization/summarisation",
    "tokenization/tokenisation", "quantization/quantisation",
    "visualization/visualisation", "visualizations/visualisations",
    "standardization/standardisation",
    "normalization/normalisation", "centralization/centralisation",
    "prioritization/prioritisation", "specialization/specialisation",
    "initialization/initialisation", "categorization/categorisation",
)
for stem in (
    "authoriz", "organiz", "optimiz", "customiz", "personaliz", "summariz",
    "recogniz", "specializ", "visualiz", "categoriz", "tokeniz", "quantiz",
    "centraliz", "standardiz", "normaliz", "prioritiz", "initializ", "realiz",
    "minimiz", "maximiz", "generaliz", "serializ", "utiliz", "synchroniz",
):
    for ending in ("e", "es", "ed", "ing", "er", "ers", "able"):
        RULES[stem + ending] = stem[:-1] + "s" + ending
RULES = {word: replacement for word, replacement in RULES.items() if word != replacement}

WORD = re.compile(r"(?<![A-Za-z0-9_/@])(?:%s)(?![A-Za-z0-9_/@])" % "|".join(map(re.escape, sorted(RULES, key=len, reverse=True))), re.I)
# Restrict the noun-only licence rule to clear editorial noun contexts.
# "license a program" and an API named License remain untouched.
NOUN_LICENSE = re.compile(
    r"\b(?:a|the|its|their|our|your|own|model|software|individual|model card and|runtime,)\s+(licenses?)\b",
    re.I,
)
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
# Mask complete linked names & reference-style links, inline code, HTML, URLs,
# email, and paired quotations, retaining offsets to locate reported words.
MASK = re.compile(
    r"`+.*?`+"
    r"|!?\[[^\]\n]*\]\([^\n]*?\)"
    r"|!?\[[^\]\n]*\]\[[^\]\n]*\]"
    r"|(?:https?://|www\.)[^\s<>]+"
    r"|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"
    r"|<[^<>\n]+>"
    r'|"[^"\n]+"|“[^”\n]+”'
    r"|(?<!\w)'[^'\n]+'(?!\w)|(?<!\w)‘[^’\n]+’(?!\w)"
)

@dataclass(frozen=True)
class Finding:
    line: int
    column: int
    word: str
    suggestion: str

def findings(markdown):
    fence = None
    comment = False
    for number, line in enumerate(markdown.splitlines(), 1):
        if comment:
            if "-->" in line:
                comment = False
            continue
        if "<!--" in line:
            line, tail = line.split("<!--", 1)
            comment = "-->" not in tail
        marker = FENCE.match(line)
        if marker:
            run = marker.group(1)
            if not fence:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence) and not line[marker.end():].strip():
                fence = None
            continue
        if fence or line.startswith(("    ", "\t")) or re.match(r"^\s*>", line):
            continue
        if re.match(r"^\s*\[[^\]]+\]:", line):
            continue
        scan = MASK.sub(lambda match: " " * len(match.group()), line)
        words = [(m.start(), m.group(), RULES[m.group().lower()]) for m in WORD.finditer(scan)]
        words.extend((m.start(1), m.group(1), m.group(1).lower().replace("license", "licence")) for m in NOUN_LICENSE.finditer(scan))
        for offset, word, replacement in sorted(words):
            if word == word.lower():
                yield Finding(number, offset + 1, word, replacement)
            elif word == word.capitalize():
                yield Finding(number, offset + 1, word, replacement.capitalize())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--strict", action="store_true", help="Fail if reviewed house-style vocabulary is found.")
    args = parser.parse_args()
    files = sorted((args.root / "guides").glob("*/README.md"))
    if not files:
        parser.error("No canonical guides found")
    count = 0
    for path in files:
        for finding in findings(path.read_text(encoding="utf-8")):
            count += 1
            print(f"{path.relative_to(args.root)}:{finding.line}:{finding.column}: {finding.word} → {finding.suggestion}")
    print(f"British English: {len(files)} canonical guides/statement checked; {count} possible house-style issue(s).")
    return int(args.strict and count > 0)

if __name__ == "__main__":
    raise SystemExit(main())

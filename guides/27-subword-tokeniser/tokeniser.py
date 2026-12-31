"""Byte-pair encoding for fictional repair notes. MIT licence."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def join_pair(ids, pair, new_id):
    result = []
    i = 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            result.append(new_id)
            i += 2
        else:
            result.append(ids[i])
            i += 1
    return result


def train(notes, limit=12):
    rows = [list(note.encode("utf-8")) for note in notes]
    merges = []
    for new_id in range(256, 256 + limit):
        counts = Counter(pair for row in rows for pair in zip(row, row[1:]))
        if not counts:
            break
        pair = min(counts, key=lambda p: (-counts[p], p))
        if counts[pair] < 2:
            break
        merges.append(pair)
        rows = [join_pair(row, pair, new_id) for row in rows]
    return merges


def encode(note, merges):
    ids = list(note.encode("utf-8"))
    for new_id, pair in enumerate(merges, 256):
        ids = join_pair(ids, pair, new_id)
    return ids


def vocabulary(merges):
    pieces = [bytes([value]) for value in range(256)]
    for left, right in merges:
        pieces.append(pieces[left] + pieces[right])
    return pieces


def decode(ids, pieces):
    return b"".join(pieces[i] for i in ids).decode("utf-8")


def save(path, merges):
    path.write_text(json.dumps(merges) + "\n", encoding="utf-8")


def load(path):
    return [tuple(pair) for pair in json.loads(path.read_text(encoding="utf-8"))]


def notes(filename):
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("train").add_argument("table", type=Path)
    inspect = commands.add_parser("encode")
    inspect.add_argument("table", type=Path)
    inspect.add_argument("note", nargs="?")
    args = parser.parse_args()
    if args.command == "train":
        merges = train(notes("training.json"))
        save(args.table, merges)
        print("Ordered merges:", merges)
        return
    merges = load(args.table)
    pieces = vocabulary(merges)
    print("Vocabulary size:", len(pieces))
    for note in [args.note] if args.note is not None else notes("held-out.json"):
        ids = encode(note, merges)
        print(repr(note), "UTF-8 bytes / initial tokens:", len(note.encode("utf-8")),
              "final tokens:", len(ids))
        print("IDs:", ids)
        print("Pieces:", [pieces[i] for i in ids])
        assert decode(ids, pieces) == note


if __name__ == "__main__":
    main()

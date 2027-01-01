# Digital Veil — Guide 27: Build a subword tokeniser

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-31 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/27-subword-tokeniser/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/27-subword-tokeniser

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 4 of 5 · Permanent guide ID 27.

Previous lesson: [Inside your first language model](https://digitalveil.co.uk/guides/14-how-a-language-model-works/) · Next lesson: [Open weights and how to inspect a model file](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/)

## Short answer

You can build and test a **byte-pair encoding (BPE) subword tokeniser** from scratch on any laptop CPU using **Python 3.8+ and only the standard library** (zero third-party packages, network-free, £0 cost). Starting from 256 raw UTF-8 byte IDs on four fictional repair-café notes, the trainer learns 9 merges (vocabulary size 265), cutting two held-out notes from **29 bytes to 20 tokens** while keeping exact UTF-8 byte round-trip decoding for accents and emoji. **What it is not:** a tokeniser only maps text to integer IDs — it is not a language model and predicts no text on its own.

## Evidence

- Verified local fixture counts (31 December 2026): 9 learned merges produce 265 token IDs; held-out `lamp at café 🔧` drops from 18 UTF-8 bytes to 14 tokens, and `loose clamp` drops from 11 bytes to 6 tokens (29 bytes → 20 tokens total).
- Automated unit tests (`test_tokeniser.py`) verify exact merge order, tie-breaking by lowest byte-ID pair, saved/reloaded IDs, overlapping repeats, empty input and unseen Unicode round trips.
- Tested here: exact BPE merge order, token IDs and UTF-8 byte round trips on fictional notes. Not tested: no language model is trained and no real-corpus compression benchmark is claimed.


## How does a byte-pair encoding (BPE) subword tokeniser work?

A volunteer at a fictional repair café writes `lamp at café 🔧`. How many prediction steps would a language model need to emit this note one token at a time? It depends on the tokeniser. Start with one token for each UTF-8 byte. The note has 11 ASCII letters or spaces before the é, two bytes for é, one space and four bytes for the spanner. Count the bytes yourself before training.

Use Python 3.8+ on any laptop CPU. After downloading the files, every command works offline with the standard library. Save the [training notes](https://digitalveil.co.uk/guides/27-subword-tokeniser/training.json), [held-out notes](https://digitalveil.co.uk/guides/27-subword-tokeniser/held-out.json), [tokeniser](https://digitalveil.co.uk/guides/27-subword-tokeniser/tokeniser.py) and [tests](https://digitalveil.co.uk/guides/27-subword-tokeniser/test_tokeniser.py) together. Alternatively, start from the public source checkout.

```sh
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/27-subword-tokeniser
python3 -c "print(len('lamp at café 🔧'.encode('utf-8')))"
```

On Windows use `py -3` wherever a command uses `python3`. The result is 18. Keep both notes in the held-out file aside until the merge table is fixed. Training on them would let the tokeniser memorise the examples used to judge it.

## Trace the first merge

Read the four training notes aloud: `lamp dim`, `lamp fixed`, `clamp loose`, `lamp loose`. Underline each adjacent pair inside each note, including spaces. Four pairs tie on four occurrences each. Their byte IDs are `la = (108, 97)`, `am = (97, 109)`, `mp = (109, 112)` and `p␠ = (112, 32)`, where ␠ marks a space. Compare the left ID first, then the right. The smallest pair is `am`, so give it ID 256. The first four letters of the first note now read `[108, 256, 112]`.

Open `train` in the download. It starts each note as a separate list of bytes, counts neighbouring IDs, chooses the most frequent pair using that tie rule and recounts after every merge. In the next round the pair `(108, 256)` wins and becomes ID 257, the piece `lam`. Stop after twelve rounds or when no pair occurs twice. Counting includes overlapping matches. Replacing consumes both IDs and continues from the next unused position. In `aaa` you can count two adjacent `aa` pairs but can replace only the first.

## Freeze the table and encode

```sh
python3 tokeniser.py train merges.json
python3 tokeniser.py encode merges.json
python3 tokeniser.py encode merges.json "café 🔧"
python3 -m unittest -v
```

The JSON array records each winning pair in order. Its first entry defines ID 256, its second defines 257, and so on. Encoding starts from the new note’s bytes and replays those replacements in the saved order. Decoding expands each ID to its bytes, joins them, then decodes UTF-8 once. Individual pieces can be fragments of a character. Inspect the four separate byte pieces printed for the spanner.

## Read the held-out result

On the supplied fictional fixtures the nine merges give a vocabulary of 265 IDs, including the original 256. The first note falls from 18 byte tokens to 14 tokens because the learned piece `lamp ` includes its trailing space. The second, `loose clamp`, falls from 11 to 6. Look at its last two pieces, `lam` and `p`. Without a following space the rule for `p␠` cannot fire. Together the notes take 20 tokens for 29 original bytes. File compression also depends on how IDs and the merge table are stored.

The offline tests check exact merge order and held-out IDs after saving and loading, note boundaries, overlapping repeats, empty input and unseen Unicode. These fixture counts measure sequence length. They give no estimate of next-token accuracy on real repair notes.

## What does one space change?

Write down the IDs you expect for `lamp` at the end of a note. Then add one space after the p. Which version takes fewer tokens? Keep the quotes in these commands so the shell passes the final space to Python.

```sh
python3 tokeniser.py encode merges.json "lamp"
python3 tokeniser.py encode merges.json "lamp "
```

For `lamp`, the first two merges build `lam` (257), leaving `p` (112) on its own. With a space, the third merge joins `p` and the space into ID 258. The fourth joins 257 and 258 into ID 259. Adding a byte has shortened the sequence from two tokens to one. Decode 259 and the space comes back with the word.

## Carry the same targets into the next lab

Keep the merge table and both fixture files. For `loose clamp`, the encoder prints `[260, 263, 32, 99, 257, 112]`. Cover the first ID to read the five targets. Cover the last ID instead to read the five inputs. At the first position the model sees `lo` (260) and must predict `ose` (263). At the last position the correct next piece is `p` (112).

Repeat the shift for the 14-token note. It supplies 13 targets, giving 18 scored predictions across the two notes. Joining the notes before shifting would add a spurious question about what follows the end of the first job. Keep the notes separate and score both predictors on these same 18 targets when comparing their held-out losses.

## Retrain after changing one job note

Suppose the first job had been `loose hinge` instead of `lamp dim`. The training set would then contain `loose` three times. Predict how the new table will split the first word of `loose clamp`. In the lab directory, start `python3` and enter the following lines. They change the first note in memory and save the new table alongside `merges.json`.

```python
from pathlib import Path
from tokeniser import notes, save, train

jobs = notes("training.json")
jobs[0] = "loose hinge"
save(Path("merges-hinge.json"), train(jobs))
exit()
```

Back in the terminal, encode the same two held-out notes with each table. Look at both the IDs and the bytes printed beside them.

```sh
python3 tokeniser.py encode merges.json
python3 tokeniser.py encode merges-hinge.json
```

For `loose clamp`, the original table starts with `lo` (260) and `ose` (263). The new table builds `lo` and `os`, joins them into `loos`, then adds `e`. Its first token now covers the whole word. Read each line below as the pieces of the same note, with ␠ marking its space.

```text
Original   lo (260)     ose (263)   ␠ (32)   c (99)   lam (257)   p (112)
Retrained  loose (263)              ␠ (32)   c (99)   lam (258)   p (112)
```

The second encoding saves one token, dropping from six to five. The other held-out note, `lamp at café 🔧`, still takes 14 tokens. Its opening piece still covers `lamp `, including the space, but its ID moves from 259 to 262. Across both notes the total falls from 20 tokens to 19.

Imagine a predictor trained with the original table emits ID 263. Its intended text is `ose`. Decoding that same prediction with the retrained table would print `loose`. Both tables contain 265 IDs, so checking vocabulary size alone would miss the mistake. Keep `merges.json` with the original predictor and use that pair for the next lab.

The example code and fixtures are available under the [MIT licence](https://digitalveil.co.uk/guides/27-subword-tokeniser/LICENSE.txt).

Next planned lesson: Train a neural next-token predictor (not yet published).

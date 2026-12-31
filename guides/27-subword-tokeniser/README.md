# Digital Veil — Guide 27: Build a subword tokeniser

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-31 · Updated 2026-12-31 · Edition 2026-12-31.1.

Canonical guide: https://digitalveil.co.uk/guides/27-subword-tokeniser/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/27-subword-tokeniser

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 4 of 4 · Permanent guide ID 27.

Previous lesson: [Inside your first language model](https://digitalveil.co.uk/guides/14-how-a-language-model-works/)

## Count a new job note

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

On the supplied fictional fixtures the nine merges give a vocabulary of 265 IDs, including the original 256. The first note falls from 18 byte tokens to 14 tokens because the learned piece `lamp ` includes its trailing space. The second, `loose clamp`, falls from 11 to 6. Look at its last two pieces, `lam` and `p`. Without a following space the rule for `p␠` cannot fire. Together the notes take 20 prediction positions for 29 original bytes. File compression also depends on how IDs and the merge table are stored.

The offline tests check exact merge order and held-out IDs after saving and loading, note boundaries, overlapping repeats, empty input and unseen Unicode. These fixture counts measure sequence length. They give no estimate of next-token accuracy on real repair notes.

## Carry the same targets into the next lab

Keep the merge table and both fixture files. For each note independently, take the encoded IDs except the last as inputs and the same IDs except the first as targets. For `loose clamp`, the first training-style question would be whether ID 263 follows ID 260. Keep that note held out when comparing the count-based baseline with the neural predictor. Both must predict the same positions with the same vocabulary for their losses to be comparable.

For a variation, replace one training note with another fictional job, save a second table and compare the pieces on the original held-out notes. A changed ID can represent different bytes in the two tables. Keep each table with the model trained on its IDs.

The example code and fixtures are available under the [MIT licence](https://digitalveil.co.uk/guides/27-subword-tokeniser/LICENSE.txt).

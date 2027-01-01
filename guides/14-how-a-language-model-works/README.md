# Digital Veil — Guide 14: Inside your first language model: from counts to text

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/14-how-a-language-model-works/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/14-how-a-language-model-works

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 3 of 5 · Permanent guide ID 14.

Requirements: Read Train your first language model from scratch (Guide 03) first. Browser exercises need no installation; Python is optional.

Recommended preparation: [Train your first language model from scratch](https://digitalveil.co.uk/guides/03-train-first-language-model/).

Previous lesson: [Train your first language model from scratch](https://digitalveil.co.uk/guides/03-train-first-language-model/)

## Short answer

This interactive walkthrough opens up the tiny character language model from Guide 03 using just six training characters (`banana`), tracing **tokenisation, bigram transition counts, Laplace smoothing, cross-entropy loss and temperature sampling** step by step in your browser (£0, no installation required; Python optional). **What it is not:** this is a transparent mathematical walkthrough of a character bigram model, not a Transformer or modern LLM.

## Evidence

- Primary references: [Jurafsky & Martin, Speech and Language Processing — N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/) and [Attention Is All You Need (Vaswani et al., 2017)](https://arxiv.org/abs/1706.03762), reviewed 31 December 2026.
- Tested here: automated verification of the exact `banana` transition counts, smoothed probabilities, cross-entropy maths and interactive browser sample. Not tested: not a real Transformer.


You have trained a tiny character model in [Guide 03](https://digitalveil.co.uk/guides/03-train-first-language-model/). Now open the model up. We will follow the same Python functions with just six training characters: `banana`.

The whole journey is: training text → tokens → transition counts → probabilities → held-out evaluation → generated text. The trained state is saved as JSON. There are no embeddings, attention layers, neural weights or gradient descent. This is a statistical bigram model, not a large language model, but its prediction objective is a useful starting point.

## 1. How does a language model turn text into probabilities? (Tokenisation)

The function `tokens(text, vocab)` maps every known character to itself and everything else to one special unknown token, `<UNK>`.

```text
Training:   b  a  n  a  n  a
Vocabulary: a  b  n  <UNK>
Input bank: b  a  n  <UNK>
```

These are four possible tokens, not four words. Spaces, punctuation and line breaks would also be tokens if they appeared in the training text. The original Python builds its vocabulary only from the training text; a character such as k in bank or d in band is unseen and gets mapped to the unknown symbol. GPT-style tokenisers generally map chunks of text (often subwords or bytes) to integer IDs instead.

## 2. Training — count neighbouring pairs

The function `train(text, alpha=1.0)` examines each adjacent pair in banana:

```text
b→a   a→n   n→a   a→n   n→a
```

Six characters produce five transitions. The first character has no previous one, and the last has no next one. Neither a start nor an end token is inserted by this particular implementation.

The following table expands the model's sparse counts into four rows and four columns. The row is the previous token; the column is the next token.

| Previous / next | a | b | n | UNK |
| --- | --- | --- | --- | --- |
| a | 0 | 0 | 2 | 0 |
| b | 1 | 0 | 0 | 0 |
| n | 2 | 0 | 0 | 0 |
| UNK | 0 | 0 | 0 | 0 |

The three nonzero entries represent everything the model learned about transitions. The saved model also stores the vocabulary and smoothing parameter. It does not store a sentence representation or understand that a banana is fruit.

```json
{
  "vocab": ["a", "b", "n", "<UNK>"],
  "counts": {"b": {"a": 1}, "a": {"n": 2}, "n": {"a": 2}},
  "alpha": 1.0
}
```

## 3. Prediction — convert counts into probabilities

The function `probabilities(model, previous)` turns one row of the count table into a distribution. For previous token x and candidate next token y, the add-alpha formula is:

```text
P(y | x) = (count(x,y) + α) / (count(x) + α × V)
```

V is the vocabulary size, here four; count(x) is the number of observed transitions leaving x. Alpha is positive. With alpha = 1, the next token n after a has probability (2 + 1) / (2 + 4 × 1) = 0.5. Each of the other three choices has probability 1/6, or about 16.7%. Together they sum to 100%.

Without smoothing, a pair not observed in training would have zero probability. That would make the negative log likelihood of an unseen pair infinite. Alpha near zero concentrates probability on the observed pairs; as alpha grows, the distribution approaches uniform. An entirely unseen row is uniform for every positive alpha. Alpha cannot be zero in our Python implementation.

On the interactive version of this guide, select a previous token and vary alpha to see the distribution and calculation change. No new training is performed when you adjust smoothing; the same five counts are used.

## 4. Evaluation — test on different text

The function `evaluate(model, held_out)` asks how much probability the model assigns to the correct next token. Use the separate example band, tokenised as b, a, n, UNK. Each prediction uses the actual previous validation token, not a generated token.

At alpha = 1 the model assigns these probabilities:

| Correct transition | Probability |
| --- | --- |
| b → a | 2/5 = 40.0% |
| a → n | 3/6 = 50.0% |
| n → UNK | 1/6 = 16.7% |

The negative natural logarithm of each probability gives its loss. Averaging the three losses gives cross-entropy and taking the exponential gives perplexity:

```text
loss = -(ln(0.4) + ln(0.5) + ln(1/6)) / 3
     ≈ 1.134 nats
perplexity = exp(loss) ≈ 3.107
```

A uniform distribution over four symbols has loss ln(4) and perplexity 4. A perfect assignment has perplexity 1. The lower toy-model perplexity here means it assigns higher probability, on average in log space, to these three validation targets than uniform guessing. It does not mean the model is 3.107 times better, and it is not an accuracy percentage. Only compare perplexity on the same data and tokeniser.

The interactive evaluation below is a worked example with a three-transition fixture. It is not independent evidence of real language ability: banana and band even share an initial pair. If you tune alpha using this validation sample, you need a fresh test set for unbiased evaluation. The actual Guide 03 run used 518 training characters, 150 validation targets, vocabulary size 25, and achieved 9.87 perplexity against 25.00 uniform. Keep those results separate from these miniature calculations.

## 5. Generation — feed the prediction back into the model

The function `generate(model, prompt, length, seed)` starts with the final token of a prompt. Given b, at alpha = 1 it samples the next token from a (40%), b (20%), n (20%) or UNK (20%). If it samples a, the next prediction uses a's row instead, where n has probability 50%. Repeat one step at a time.

```text
b → sample a → ba → sample n → ban → sample a → bana …
```

One possible sequence is illustrated, not guaranteed. The model samples rather than always choosing the highest-probability token. A sampled UNK is printed as a question mark but the internal next context remains UNK, as in the Python. This is autoregressive generation: the newly produced token becomes part of the next prediction. Our model only remembers the last token; a GPT-style decoder uses a much longer bounded context.

Use Generate next token in the web exercise to follow the sampled transition, then reset to b. The browser uses its own random-number generator, not Python's seeded sequence.

## 6. The command line — connect the pieces

The `main()` function exposes two commands. Training reads the training file, fits counts, evaluates on validation text and writes JSON. Generation loads JSON and samples; it does not train again.

```bash
cd guides/guides/03-train-first-language-model
python tiny_lm.py train
python tiny_lm.py generate --prompt "make " --length 80 --seed 7
```

To reproduce the tiny banana example exactly, use Python's standard library to call the same functions, from that directory:

```python
from tiny_lm import train, tokens, probabilities, evaluate, generate
m = train("banana", alpha=1.0)
print(m)
print(tokens("bank", m["vocab"]))
print(probabilities(m, "a"))
print(evaluate(m, "band"))
print(generate(m, "b", length=12, seed=7))
```

Use the actual file name `tiny_lm.py`, not bigram.py. Read the [original source](https://github.com/alexanderkustov/guides/blob/master/guides/03-train-first-language-model/tiny_lm.py) and run its seven tests using `python -m unittest -v test_tiny_lm`.

The companion browser example is dependency-free. Its [source](https://github.com/alexanderkustov/guides/blob/master/guides/14-how-a-language-model-works/bigram-demo.mjs) uses the same formulas. Run `node --test bigram-demo.test.mjs` in the Guide 14 directory to check transition counts, smoothing, evaluation and sampling. All five tests pass; compared with the original Python at alpha 0.1, 1 and 5, probabilities for every previous token and the validation cross-entropy and perplexity agree to within 10⁻¹². Browser sampling is not a replay of Python's random sequence.

## 7. What this shares with GPT — and what it does not

| Feature | Our bigram | GPT-style language model |
| --- | --- | --- |
| Token | Character | Typically subword or byte |
| Context | One previous token | Many preceding tokens |
| Learned state | Counts | Numeric weights |
| Fitting method | Counting | Gradient-based optimisation |
| Attention | None | Causal self-attention |
| Output | Next-token probabilities | Next-token probabilities |
| Generation | Autoregressive | Autoregressive |
| Evaluation | Cross-entropy | Cross-entropy (among other metrics) |

Modern autoregressive language models usually learn to predict the next token through cross-entropy training, alongside other objectives or post-training stages. They can model relationships between distant tokens through learned embeddings, attention and feed-forward layers. The similarity is the prediction interface, not the quality or inner mechanism. Our bigram cannot answer questions, reason or follow instructions.

## 8. The road from a bigram to an LLM

- Bigram: the previous token sets the distribution. You are here.
- N-gram: condition on more preceding tokens; counts rapidly become sparse.
- Embeddings: replace individual symbols with trainable vectors.
- Neural language model: learn weights by minimising prediction loss through gradient descent.
- Self-attention: compute which preceding positions influence a token's representation.
- Transformer decoder: combine masked attention, feed-forward layers and residual connections.
- Large language model: scale data, parameters and compute, then evaluate, adapt and deploy carefully.

This is a teaching progression, not the sole historical path to language modelling.

**Next:** [Build a subword tokeniser](https://digitalveil.co.uk/guides/27-subword-tokeniser/). Follow a repair note from UTF-8 bytes to the IDs a predictor will see.

References: [Speech and Language Processing — N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/) and [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Return to [Guide 03](https://digitalveil.co.uk/guides/03-train-first-language-model/) to run the complete code.

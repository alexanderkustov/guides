# Digital Veil — Guide 03: Train your first language model from scratch

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/03-train-first-language-model/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/03-train-first-language-model

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 2 of 5 · Permanent guide ID 03.

Requirements: Python 3.10+; no packages, pretrained model or GPU.

Previous lesson: [Five foundational AI research papers: a guided reading path from Turing to Transformers](https://digitalveil.co.uk/guides/17-foundational-ai-papers/) · Next lesson: [Inside your first language model: from counts to text](https://digitalveil.co.uk/guides/14-how-a-language-model-works/)

## Short answer

Yes — you can train a tiny character-level bigram language model from scratch on any laptop CPU using **Python 3.10+ with zero third-party packages**, no GPU, no pretrained weights and £0 API cost. It counts adjacent character pairs in 518 training characters, applies Laplace smoothing, saves a 3,163-byte JSON model, and drops held-out perplexity from **25.00** (uniform guessing) to **9.87** on 150 held-out targets. **What it is not:** this is a tiny statistical character model, not an LLM — it cannot reason, answer questions or follow instructions.

## Evidence

- Measured CPU run (Python 3.12.16, checked-in sample files): 518 training characters, 150 held-out targets, 25-token vocabulary, uniform baseline perplexity 25.00, trained held-out cross-entropy 2.2895 nats/token, trained perplexity 9.87, saved `model.json` 3,163 bytes.
- Seven automated unit tests in `test_tiny_lm.py` verify counts, probability normalisation, Laplace smoothing, unknown tokens, evaluation and seeded sampling.
- Tested here: deterministic CPU training, evaluation and sampling on miniature household notes. Not tested: not a neural network or LLM, and perplexity is not comparable to subword LLM benchmarks.


Every large language model starts with a deceptively simple task: predict what comes next. Before running someone else's model, let's build the smallest useful teaching example of that process ourselves.

You need Python 3.10 or newer. No GPU, model download, library installation, subscription or API key. The example learns from two tiny, original sample text files about everyday tasks. It saves the fitted model to a file you can inspect.

**This is a tiny statistical language model, not an LLM.** It cannot reason, answer questions or follow instructions. It teaches the core ideas we will use when we build a neural model and, later, a Transformer.

Want to understand the model rather than just run it? Read [Guide 14: Inside your first language model: from counts to text](https://digitalveil.co.uk/guides/14-how-a-language-model-works/) for an interactive walkthrough of every function, using the six characters in banana.

## 1. How do you train a tiny language model without a GPU? (Tokenisation)

Start with the phrase `make tea`. A modern model might split it into subwords, but our first tokeniser simply treats every character, including spaces and newlines, as a token. Build a vocabulary of unique characters using only the training data, plus one special unknown token.

The included [training data](https://github.com/alexanderkustov/guides/blob/master/guides/03-train-first-language-model/data/train.txt) contains short household notes such as:

```text
make tea before work
buy milk and eggs
call the dentist on monday
```

Keep the separate [held-out text](https://github.com/alexanderkustov/guides/blob/master/guides/03-train-first-language-model/data/valid.txt) away from training. We will use it only to evaluate predictions. In a real project, collect appropriately licensed data, remove personal information and duplicates, and make separate training, validation and final test splits.

## 2. Learn to predict the next character

A bigram model sees only the previous token. It counts how often each observed pair occurs in the training data. For example, after the letter t, what character is most likely?

For each possible next character, divide its count plus one by the total outgoing count plus the vocabulary size. Adding one (Laplace smoothing) avoids assigning zero probability to a new pair. The learned count table is the model; no neural network or gradient descent is involved yet.

```python
for left, right in zip(text, text[1:]):
    counts.setdefault(left, Counter())[right] += 1
```

Modern neural networks learn much richer conditional probabilities using numeric weights, multiple layers and more context. But both approaches need a probability distribution over the next token.

## 3. Train it yourself

Clone the source and run the training command:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/03-train-first-language-model
python tiny_lm.py train
python tiny_lm.py generate --prompt "make " --length 60 --seed 7
```

Use python3 instead of python where needed. The first command learns the counts, saves model.json, and evaluates on the supplied held-out file. The second loads the saved model and samples one character at a time, feeding each character back into the model. The seed makes sampling repeatable in the same runtime.

Try another training file with `--train` and a separate evaluation file with `--valid`. Keep your own data outside the public repository and do not commit fitted models that may encode private or unauthorised training text.

## 4. Measure whether training helped

In our actual CPU run using Python 3.12.16 and the checked-in sample files:

- Training characters: 518
- Held-out next-character targets: 150
- Vocabulary: 25 tokens, including unknown
- Untrained uniform baseline perplexity: 25.00
- Trained held-out cross-entropy: 2.2895 nats per token
- Trained held-out perplexity: 9.87
- Saved model: 3,163 bytes

Cross-entropy here is the mean negative log probability of the actual next character. Perplexity is exp(cross-entropy). Lower is better when comparing on the same data with the same tokeniser. The model learned some useful patterns compared with uniformly guessing characters, but this is a single miniature dataset, not a benchmark of language understanding or a result comparable to an LLM's token-level perplexity.

One real generated continuation with the command above:

```text
make fcm nd m
m aitadkylg? te aftegoml acnfgngerkalkusd?ais l rnk
```

It is mostly nonsense. That's the point: learning local character patterns does not mean understanding language. A question mark represents an unknown token sampled by this toy model.

Run the seven included [tests](https://github.com/alexanderkustov/guides/blob/master/guides/03-train-first-language-model/test_tiny_lm.py) to check counts, probability normalisation, smoothing, unknown characters, evaluation and repeatable sampling:

```bash
python -m unittest -v test_tiny_lm
```

Try changing the smoothing value with --alpha, or compare a trigram model that looks at two previous tokens. The held-out text is a teaching example; if you use it to tune the model, reserve a new untouched test set for the final comparison.

## 5. The road to your own LLM

This is the first lab in our Build an LLM from scratch track. Each subsequent lab will add one missing concept:

1. Tokenisation and vocabulary: build a subword tokeniser.
2. Neural next-token prediction: gradients, learned weights and cross-entropy.
3. Attention: calculate how earlier tokens influence predictions.
4. A miniature GPT-style Transformer: embeddings, masked attention and decoder blocks.
5. Pretraining and evaluation: datasets, batching, optimisers, checkpoints and test data.
6. Adaptation: instruction tuning and parameter-efficient fine-tuning.
7. Inference: sampling, quantisation, serving and measuring latency and memory.
8. Scaling: GPUs, distributed training, data provenance and realistic cost.

The aim is to understand and reproduce the stack from first principles. A tiny educational implementation is attainable on a laptop; training a useful large model requires far more data, compute, evaluation and engineering.

[Source and tests](https://github.com/alexanderkustov/guides/blob/master/guides/03-train-first-language-model/tiny_lm.py) are MIT-licensed in this guide directory.

### References

- [Speech and Language Processing, N-gram Language Models, Jurafsky and Martin](https://web.stanford.edu/~jurafsky/slp3/) — further reading on bigrams, smoothing and perplexity.
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) — the original Transformer paper, for a subsequent lab.

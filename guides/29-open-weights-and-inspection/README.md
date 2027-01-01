# Digital Veil — Guide 29: Open weights and how to inspect a model file

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2027-01-01 · Updated 2027-01-01 · Edition 2027-01-01.3.

Canonical guide: https://digitalveil.co.uk/guides/29-open-weights-and-inspection/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/29-open-weights-and-inspection

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 5 of 5 · Permanent guide ID 29.

Requirements: Python 3.9+ and a terminal. All offline fixtures and tests use only the Python standard library on a laptop CPU. Optional local model inspection uses Ollama or a downloaded `.gguf`/`.safetensors` file.

Recommended preparation: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/) and [Build a subword tokeniser](https://digitalveil.co.uk/guides/27-subword-tokeniser/).

Previous lesson: [Build a subword tokeniser](https://digitalveil.co.uk/guides/27-subword-tokeniser/)

## Short answer

**Open weights** means a publisher releases a model's trained numerical parameters, architecture configuration and tokeniser so you can run inference on your own hardware under a stated licence — without necessarily releasing the training datasets or training scripts required for fully open-source AI. You can inspect what is physically inside a `safetensors` or `GGUF` checkpoint in seconds using **Python 3.9+ and zero third-party packages** (£0 cost, offline) via [inspect_weights.py](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/inspect_weights.py): verify container safety, read metadata, licences, chat templates, tensor shapes and SHA-256 digests without loading weights into RAM. **Main limit:** inspecting files proves container format and provenance, never model honesty, accuracy or safety — behaviour still requires empirical testing.

## Evidence

- Verified offline fixture suite (1 January 2027): generates and parses a 357-byte `safetensors` fixture (2 tensors, 16 parameters, `F32`/`F16`), a 573-byte `GGUF` v3 fixture (6 metadata keys, 2 tensors, 24 parameters, `F16`/`Q4_K`), and a 5-byte raw pickle stub rejected with exit code `3`.
- Automated unit tests ([test_inspect_weights.py](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/test_inspect_weights.py)): 8 network-free tests verify exact tensor counts, metadata decoding, out-of-bounds offset rejection, truncated GGUF rejection, raw and ZIP-wrapped PyTorch pickle refusal, and SHA-256 verification.
- Tested here: binary header parsing, container safety checks and digest verification on synthetic fixtures. Not tested: no real multi-gigabyte model behaviour or backdoor detection is claimed; file inspection does not audit neural activations.

## What does "open weights" actually mean?

When someone says a model is "open", they usually mean one of three very different things. Separating them avoids legal surprises and false security assumptions:

| Release type | What you receive | Can you run it offline? | Can you reproduce training from scratch? |
|---|---|---|---|
| **Closed / API-only** | A hosted network endpoint | No | No |
| **Open weights** | Trained numeric parameter files (weights), architecture config, tokeniser and a licence | Yes (on suitable hardware) | Usually no — training data, filtering and recipes are often withheld |
| **Fully open-source AI** | Weights, training code, data-preparation pipeline and accessible/documented training data under an open licence | Yes | Yes, given compute |

Two practical consequences follow immediately:

1. **Check the licence, not the marketing label.** Some open-weight models use permissive licences such as Apache 2.0 or MIT; others attach custom terms restricting commercial scale, acceptable use or derivative training.
2. **Weights are numbers, not source code.** You cannot open a weight file and read an `if/else` rule explaining why a model answered a question a certain way.

## What is physically inside a safetensors or GGUF file?

Before you run a downloaded checkpoint, you can — and should — check what kind of container it is.

- **`safetensors` (standard on Hugging Face):** Starts with an 8-byte little-endian unsigned integer (`uint64`) giving the header length, followed by plain UTF-8 JSON mapping each tensor name to its `dtype`, `shape` and byte `data_offsets`, plus an optional `__metadata__` object. Everything after the header is raw numeric tensor bytes. There is no executable code in the format.
- **`GGUF` (used by `llama.cpp` and Ollama):** Starts with the 4-byte ASCII magic `GGUF`, a version (`2` or `3`), a tensor count and a metadata key-value count. The header stores typed metadata — architecture, licence, context length, tokeniser vocabulary, chat template — followed by the tensor directory (names, dimensions, quantisation types such as `F16` or `Q4_K`, and offsets) and raw tensor blocks. Again, it is data-only.
- **Legacy PyTorch `.bin` / `.pt` (Python `pickle`):** Python's `pickle` format is a stack-based virtual machine that can execute arbitrary Python code when deserialised. Treat untrusted `.pt`/`.bin` pickle files — and Hugging Face repositories that ask you to set `trust_remote_code=True` — as running untrusted code on your machine.

## Inspect the offline fixtures with zero-dependency Python

Download [inspect_weights.py](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/inspect_weights.py), [test_inspect_weights.py](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/test_inspect_weights.py), [README.txt](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/README.txt) and [LICENSE.txt](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/LICENSE.txt) into one folder, or clone the public source repository:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/29-open-weights-and-inspection
python3 -m unittest -v test_inspect_weights
```

On Windows, use `py -3` where the commands show `python3`. All eight tests run offline in under a second.

Next, generate the three tiny synthetic fixtures (357 bytes, 573 bytes and 5 bytes) and inspect each one:

```bash
python3 inspect_weights.py make-fixtures fixtures
python3 inspect_weights.py inspect fixtures/tiny_demo.safetensors
python3 inspect_weights.py inspect fixtures/tiny_demo.gguf
python3 inspect_weights.py inspect fixtures/suspicious_demo.pt
```

What to look for in the output:

1. **`tiny_demo.safetensors`:** Reports `Data-only: True`, 2 tensors (`embed.weight` `[4, 3]` `F32` and `lm_head.bias` `[4]` `F16`), 16 total parameters, the `__metadata__` dictionary, and a 64-character SHA-256 digest. The script validates that every tensor's byte range matches its shape and dtype and fits inside the file.
2. **`tiny_demo.gguf`:** Reports `GGUF` version 3, `Data-only: True`, 2 tensors (`F16` and `Q4_K`), 24 total parameters, and highlights such as `general.architecture`, `general.license` and `tokenizer.chat_template`. Add `--json` to see the full metadata map including `tokenizer.ggml.tokens`.
3. **`suspicious_demo.pt`:** Detects the raw pickle protocol header (`0x80 0x04`), reports `Data-only: False (high_pickle_arbitrary_code_execution)`, refuses to unpickle it, and exits with status `3`.

To verify provenance against a published checksum:

```bash
python3 inspect_weights.py verify fixtures/tiny_demo.gguf --sha256 <paste-digest-here>
```

## Inspect a real local model on your machine

You can use the same habits on real models without loading gigabytes of weights into RAM.

If you use **Ollama** (configured in local-only mode as in [Guide 05](https://digitalveil.co.uk/guides/05-first-local-model/)), inspect the installed model's metadata, chat template and licence directly:

```bash
ollama show qwen3.5:0.8b
ollama show --modelfile qwen3.5:0.8b
ollama show --license qwen3.5:0.8b
```

If you have a standalone `.gguf` or `.safetensors` file on disk (for example, downloaded for `llama.cpp`), pass `--no-hash` for an instant header-only peek:

```bash
python3 inspect_weights.py inspect /path/to/model.gguf --no-hash
```

Even on a 20 GB file, header-only inspection reads only the metadata prefix and tensor table — it does not load the weights into memory. Large tokeniser arrays (such as 100,000+ vocabulary entries) are automatically summarised with their length and an 8-item preview.

## What file inspection cannot prove (and what to do instead)

Inspecting a weight file answers **supply-chain and configuration questions**:

- Is this a data-only container (`safetensors`/`GGUF`) rather than executable pickle?
- Does the SHA-256 digest match the publisher's release?
- What architecture, quantisation, context length, chat template and licence are declared?

It **cannot** answer **behavioural questions**:

- Does the model hallucinate dates, invent tool arguments or follow prompt injections?
- Does it contain hidden backdoors, unwanted refusals or memorised training text?
- Is this quantisation accurate enough for your specific task?

Because neural weights are opaque distributed representations, combine container inspection with three practical defences covered elsewhere in the handbook:

1. **Task-specific probes and evals:** Measure exact accuracy and latency on your own labelled cases ([Guide 05](https://digitalveil.co.uk/guides/05-first-local-model/) and [Guide 11](https://digitalveil.co.uk/guides/11-evaluate-local-agents/)).
2. **External guardrails:** Enforce tool allowlists, path confinement and human approval *outside* the model ([Guide 21](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/)).
3. **Adversarial testing:** Test prompt-injection and misuse scenarios empirically ([Guide 24](https://digitalveil.co.uk/guides/24-empirical-red-teaming/)).

The example code and fixtures are available under the [MIT licence](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/LICENSE.txt). Third-party models and formats retain their own licences.

### References

- [Safetensors format specification](https://huggingface.co/docs/safetensors/index) (Hugging Face)
- [GGUF format specification](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md) (ggml-org)
- [Python `pickle` security warning](https://docs.python.org/3/library/pickle.html) (Python Software Foundation)
- [Ollama CLI `show` reference](https://docs.ollama.com/cli)

Next planned lesson: Train a neural next-token predictor (not yet published).

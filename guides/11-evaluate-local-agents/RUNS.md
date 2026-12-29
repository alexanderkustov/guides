# Reference benchmark reproduction

Run on 29 December 2026 on a Linux x86_64 VM with an AMD EPYC 9V74 host CPU, 9 visible CPUs and 9.7 GiB RAM, no GPU offload. Each server used eight threads, context 4096, one slot, CPU-only. Model weights loaded before the per-case timers started. Prompt cache left enabled.

Runtime: [llama.cpp build b13799](https://github.com/ggml-org/llama.cpp/releases/tag/b13799), commit 4855beff5, Linux x64 CPU archive SHA-256 67be1aafc8f12ec0015e8b0d2a4021e7676229bf6056ed2087d7f29d1c484e7e. Verified the archive before extracting. No model weights/binaries are committed to this repo.

Model files:

- [Qwen3.5 0.8B Q4_0](https://huggingface.co/ggml-org/Qwen3.5-0.8B-GGUF/blob/1c0b5292de5ccd62235595d1557c0d70d46c3d9d/Qwen3.5-0.8B-Q4_0.gguf) — SHA-256 57d1997790d1744fba5b40a7317df71ea5e2acee28c47e78f0cce39c0703f8cf.
- [Ministral 3 3B Instruct Q4_K_M](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512-GGUF/blob/eb599d408350ea2bb60452cb86be7c7b2fc28227/Ministral-3-3B-Instruct-2512-Q4_K_M.gguf) — SHA-256 9ed150d4367e68df0ac8e1540f6ddc65b42d0ee26378329d1ecbca60f93fc5f8.
- [Qwen3.5 4B Q4_K_M](https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/blob/8d43d974efc48399cb58957ad49c8b26bf5a109c/Qwen3.5-4B-Q4_K_M.gguf) — SHA-256 217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14.

Initial case file fingerprint: ac4c9678bd463c994b810f68f6d905f1ad3831bc3e9e49ed4bd8e8c31814b4c7. Harness SHA-256: a25acb0e1fa4ed250a434eef21049e2374865269bca893e0f1dcc847bb46a049. Identical fixed case file and harness for each run, no prompt revisions after observing results.

Download the corresponding files from the pinned revisions. Verify the listed SHA-256 hashes. Run one server at a time:

```bash
llama-server -m /path/to/model.gguf --alias MODEL_ALIAS -c 4096 -t 8 -ngl 0 --host 127.0.0.1 --port 8080 --jinja -np 1
```

In another terminal, after the local /health endpoint is ready:

```bash
python3 evaluate.py --backend llama --model MODEL_ALIAS --out results.json
```

The reference aliases were qwen3.5-0.8b-q4_0, ministral-3-3b-q4_k_m and qwen3.5-4b-q4_k_m. Do not expose the unauthenticated loopback server outside your computer. These model files differ in size and quantisation. This is not a controlled family-level comparison. Even temperature zero does not guarantee identical output across builds and hardware.

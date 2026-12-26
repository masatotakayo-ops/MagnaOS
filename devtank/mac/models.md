# Local model on Apple's GPU

Run on 26 December 2026 on an Apple M4 Max with 32 GPU cores and 36 GB of memory, using Ollama 0.40.24.

Model: `qwen3.5:9b`, 4 bit (Q4_K_M), 6.6 GB on disk. It was already on this Mac, so nothing was downloaded. MLX was not tested, because Ollama was already installed.

| Run | Prompt tokens | Prompt speed, tokens per second | Output tokens | Output speed, tokens per second | Total time |
|---|---|---|---|---|---|
| Cold start, short prompt | 21 | 178 | 200 | 57.0 | 7.5 s |
| Warm, short prompt | 22 | 210 | 200 | 56.6 | 3.6 s |
| Warm, short prompt | 19 | 165 | 200 | 56.7 | 3.7 s |
| Warm, long prompt | 1281 | 555 | 187 | 56.1 | 5.7 s |

- **Output speed:** about 57 tokens per second.
- **Load time:** 3.8 seconds.
- **Memory:** Ollama reports 5.0 GB, all of it on the GPU. The model process held 7.0 GB of resident memory in total.

Settings: context of 8192 tokens, temperature 0, thinking off, one request at a time.

## Limits of this test
- Four short runs, one model, and one request at a time. Several requests at once were not measured.
- Other apps and nine unrelated containers were open.
- Speed only. Answer quality was not scored.

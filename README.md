<p align="center">
  <a href="https://murtuzasaifee.github.io/how-ai-works/">
    <img src="assets/banner.svg" alt="How AI Works: visual, step-by-step explainers, one idea at a time" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://murtuzasaifee.github.io/how-ai-works/"><img src="https://img.shields.io/badge/Open_the_live_site-9D2B25?style=for-the-badge" alt="Open the live site"></a>
</p>

<p align="center">
  Visual explainers on AI and language models.<br>
  See each idea drawn out one step at a time, right in your browser. Nothing to install.
</p>

## A look inside

<p align="center">
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/llm-anatomy.html"><img src="assets/preview-llm-anatomy.png" alt="LLM Anatomy explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/tokenization-bpe.html"><img src="assets/preview-tokenization-bpe.png" alt="Tokenization and BPE explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/rope.html"><img src="assets/preview-rope.png" alt="Rotary positional embedding explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/flash-attention.html"><img src="assets/preview-flash-attention.png" alt="FlashAttention explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/kv-cache.html"><img src="assets/preview-kv-cache.png" alt="KV Cache explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/attention-heads.html"><img src="assets/preview-attention-heads.png" alt="Attention head designs explainer" width="49%"></a>
  <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/paged-attention.html"><img src="assets/preview-paged-attention.png" alt="PagedAttention explainer" width="49%"></a>
</p>

## Learning path

New to this? Read them in order, from top to bottom.

<!-- explainers:start -->
### Start here

| # | Explainer | What you will learn |
|---|---|---|
| 1 | [LLM Anatomy Explained](https://murtuzasaifee.github.io/how-ai-works/explainers/llm-anatomy.html) | Five numbers that describe any language model: vocabulary, dimensions, layers, parameters and context window. |
| 2 | [Tokenization & BPE Explained](https://murtuzasaifee.github.io/how-ai-works/explainers/tokenization-bpe.html) | How text becomes token IDs: characters, words and subwords, then byte pair encoding trained one merge at a time. |

### Inside the transformer

| # | Explainer | What you will learn |
|---|---|---|
| 3 | [RoPE: Rotary Positional Embedding, explained](https://murtuzasaifee.github.io/how-ai-works/explainers/rope.html) | How a transformer learns word order: rotary positional embedding, explained by turning arrows. |

### Making it fast

| # | Explainer | What you will learn |
|---|---|---|
| 4 | [FlashAttention · Explained](https://murtuzasaifee.github.io/how-ai-works/explainers/flash-attention.html) | The same attention answer with far less waiting: tile the work on the GPU and never build the full score table. |
| 5 | [KV Cache · Deep Dive](https://murtuzasaifee.github.io/how-ai-works/explainers/kv-cache.html) | How language models avoid repeating work: what the KV cache stores, how much GPU memory it takes, and how serving systems manage it. |

### Fitting the cache in memory

| # | Explainer | What you will learn |
|---|---|---|
| 6 | [MHA, MQA, GQA, MLA · Deep Dive](https://murtuzasaifee.github.io/how-ai-works/explainers/attention-heads.html) | How many keys and values each token keeps: multi-head, multi-query, grouped-query and multi-head latent attention compared. |
| 7 | [PagedAttention · Deep Dive](https://murtuzasaifee.github.io/how-ai-works/explainers/paged-attention.html) | How serving systems hand out cache memory in small blocks, so more requests fit on the same GPU. |
<!-- explainers:end -->

## How to read them

| Key | Action |
|---|---|
| <kbd>→</kbd> or <kbd>Space</kbd> | Next step |
| <kbd>←</kbd> | Back |
| <kbd>F</kbd> | Full screen |

---

<p align="center">
  Made by <a href="https://github.com/Murtuzasaifee">Murtuza Saifee</a>. If an explainer helped you, star the repo.
</p>

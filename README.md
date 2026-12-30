<a href="https://murtuzasaifee.github.io/how-ai-works/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="How AI Works: a language model, opened up" width="100%">
  </picture>
</a>

<br>

You type "The cat sat on the". The model answers "mat". **What happened in between?**

These explainers open the model up and show you, one picture and one sentence at a time. They run in your browser, with nothing to install and no maths degree required.

<p align="center">
  <a href="https://murtuzasaifee.github.io/how-ai-works/"><img src="https://img.shields.io/badge/Open_the_model-9D2B25?style=for-the-badge" alt="Open the live site"></a>
</p>

## Follow the word through the model

Start at the top if this is new to you. Jump in anywhere if it is not.

<!-- explainers:start -->
### Start here

What a language model is made of, and how words become numbers.

<table>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/llm-anatomy.html"><img src="assets/preview-llm-anatomy.png" alt="LLM Anatomy Explained" width="340"></a></td>
<td><b>1. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/llm-anatomy.html">LLM Anatomy Explained</a></b><br><br>Five numbers that describe any language model: vocabulary, dimensions, layers, parameters and context window.<br><br><sub>18 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/tokenization-bpe.html"><img src="assets/preview-tokenization-bpe.png" alt="Tokenization &amp; BPE Explained" width="340"></a></td>
<td><b>2. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/tokenization-bpe.html">Tokenization &amp; BPE Explained</a></b><br><br>How text becomes token IDs: characters, words and subwords, then byte pair encoding trained one merge at a time.<br><br><sub>25 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/embeddings.html"><img src="assets/preview-embeddings.png" alt="Embeddings · Explained" width="340"></a></td>
<td><b>3. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/embeddings.html">Embeddings · Explained</a></b><br><br>How a token becomes a list of numbers that carries its meaning, and why similar words end up close together.<br><br><sub>14 scenes</sub></td></tr>
</table>

### Inside the transformer

How words exchange information, keep their order, and are processed.

<table>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/attention.html"><img src="assets/preview-attention.png" alt="Attention · Explained" width="340"></a></td>
<td><b>4. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/attention.html">Attention · Explained</a></b><br><br>How every word looks back at the others and decides which ones matter: queries, keys, values and weights, worked out by hand.<br><br><sub>16 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/rope.html"><img src="assets/preview-rope.png" alt="RoPE: Rotary Positional Embedding, explained" width="340"></a></td>
<td><b>5. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/rope.html">RoPE: Rotary Positional Embedding, explained</a></b><br><br>How a transformer learns word order: rotary positional embedding, explained by turning arrows.<br><br><sub>18 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/feed-forward.html"><img src="assets/preview-feed-forward.png" alt="Feed-Forward Layers · Explained" width="340"></a></td>
<td><b>6. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/feed-forward.html">Feed-Forward Layers · Explained</a></b><br><br>The other half of every layer: how each word is processed on its own, why this takes most of the model’s numbers, and what may be stored there.<br><br><sub>14 scenes</sub></td></tr>
</table>

### Choosing the next word

How scores for every word become one word.

<table>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/sampling.html"><img src="assets/preview-sampling.png" alt="Sampling · Explained" width="340"></a></td>
<td><b>7. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/sampling.html">Sampling · Explained</a></b><br><br>How a model picks its next word: scores, probabilities, and what temperature, top-k and top-p really change.<br><br><sub>16 scenes</sub></td></tr>
</table>

### Making it fast

How to stop the GPU waiting and repeating work.

<table>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/flash-attention.html"><img src="assets/preview-flash-attention.png" alt="FlashAttention · Explained" width="340"></a></td>
<td><b>8. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/flash-attention.html">FlashAttention · Explained</a></b><br><br>The same attention answer with far less waiting: tile the work on the GPU and never build the full score table.<br><br><sub>27 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/kv-cache.html"><img src="assets/preview-kv-cache.png" alt="KV Cache · Deep Dive" width="340"></a></td>
<td><b>9. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/kv-cache.html">KV Cache · Deep Dive</a></b><br><br>How language models avoid repeating work: what the KV cache stores, how much GPU memory it takes, and how serving systems manage it.<br><br><sub>28 scenes</sub></td></tr>
</table>

### Fitting the cache in memory

How to shrink the KV cache, then place it well.

<table>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/attention-heads.html"><img src="assets/preview-attention-heads.png" alt="MHA, MQA, GQA, MLA · Deep Dive" width="340"></a></td>
<td><b>10. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/attention-heads.html">MHA, MQA, GQA, MLA · Deep Dive</a></b><br><br>How many keys and values each token keeps: multi-head, multi-query, grouped-query and multi-head latent attention compared.<br><br><sub>20 scenes</sub></td></tr>
<tr><td width="360"><a href="https://murtuzasaifee.github.io/how-ai-works/explainers/paged-attention.html"><img src="assets/preview-paged-attention.png" alt="PagedAttention · Deep Dive" width="340"></a></td>
<td><b>11. <a href="https://murtuzasaifee.github.io/how-ai-works/explainers/paged-attention.html">PagedAttention · Deep Dive</a></b><br><br>How serving systems hand out cache memory in small blocks, so more requests fit on the same GPU.<br><br><sub>19 scenes</sub></td></tr>
</table>
<!-- explainers:end -->

## Lost for a word?

The [glossary](https://murtuzasaifee.github.io/how-ai-works/glossary.html) explains the terms, from *attention* to *vocabulary*, in a sentence or two, and links each one to the explainer that shows it.

## Reading controls

<kbd>→</kbd> or <kbd>Space</kbd> next step &nbsp;&nbsp; <kbd>←</kbd> back &nbsp;&nbsp; <kbd>F</kbd> full screen

---

<p align="center">
  Drawn and written by <a href="https://github.com/Murtuzasaifee">Murtuza Saifee</a>.<br>
  If one of these made something click, a star helps others find it.
</p>

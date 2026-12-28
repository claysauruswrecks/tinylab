---
source_url: https://blog.google/technology/developers/gemma-open-models/
ingested: 2026-12-28
kind: web-capture
sha256: f6ffb5cd25d551c92f003a572f1d31334e7e2cddf9a5f891136412f432e4aa11
---
Breadcrumb

1.  [Home](https://blog.google/)
2.   [Innovation &amp; AI](https://blog.google/innovation-and-ai/)
3.   [Technology](https://blog.google/innovation-and-ai/technology/)
4.   [Developer tools](https://blog.google/innovation-and-ai/technology/developers-tools/)

# Gemma: Introducing new state-of-the-art open models

Feb 21, 2024

\|

Gemma is built for responsible AI development from the same research and technology used to create Gemini models.

------------------------------------------------------------------------

Jeanine Banks

VP &amp; GM, Developer X

Tris Warkentin

Director, Google DeepMind

Share

------------------------------------------------------------------------

At Google, we believe in [making AI helpful for everyone](https://ai.google/). We have a long history of contributing innovations to the open community, such as with [Transformers](https://blog.research.google/2017/08/transformer-novel-neural-network.html), [TensorFlow](https://www.tensorflow.org/), [BERT](https://blog.research.google/2018/11/open-sourcing-bert-state-of-art-pre.html), [T5](https://blog.research.google/2020/02/exploring-transfer-learning-with-t5.html), [JAX](https://github.com/google/jax), [AlphaFold](https://deepmind.google/discover/blog/alphafold-a-solution-to-a-50-year-old-grand-challenge-in-biology/), and [AlphaCode](https://deepmind.google/discover/blog/competitive-programming-with-alphacode/). Today, we’re excited to introduce a new generation of open models from Google to assist developers and researchers in building AI responsibly.

## Gemma open models

[Gemma](https://ai.google.dev/gemma/?utm_source=keyword&amp;utm_medium=referral&amp;utm_campaign=gemma_cta&amp;utm_content=) is a family of lightweight, state-of-the-art [open models](https://opensource.googleblog.com/2024/02/building-open-models-responsibly-gemini-era.html) built from the same research and technology used to create the [Gemini](https://deepmind.google/technologies/gemini/#introduction) models. Developed by Google DeepMind and other teams across Google, Gemma is inspired by Gemini, and the name reflects the Latin *gemma*, meaning “precious stone.” Accompanying our model weights, we’re also releasing tools to support developer innovation, foster collaboration, and guide responsible use of Gemma models.

Gemma is available worldwide, starting today. Here are the key details to know:

- We’re releasing model weights in two sizes: [Gemma 2B and Gemma 7B](https://www.kaggle.com/models/google/gemma). Each size is released with pre-trained and instruction-tuned variants.
- A new [Responsible Generative AI Toolkit](https://ai.google.dev/responsible?utm_source=agd&amp;utm_medium=referral&amp;utm_campaign=explore-responsible&amp;utm_content) provides guidance and essential tools for creating safer AI applications with Gemma.
- We’re providing toolchains for inference and supervised fine-tuning (SFT) across all major frameworks: JAX, PyTorch, and TensorFlow through native [Keras 3.0](https://github.com/keras-team/keras).
- Ready-to-use [Colab](http://ai.google.dev/gemma/docs/get_started) and [Kaggle notebooks](https://www.kaggle.com/models/google/gemma/code), alongside integration with popular tools such as [Hugging Face](http://huggingface.co/google), [MaxText](https://github.com/google/maxtext), [NVIDIA NeMo](https://github.com/NVIDIA/GenerativeAIExamples/tree/main/models/Gemma) and [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM), make it easy to get started with Gemma.
- [Pre-trained and instruction-tuned Gemma models](https://www.kaggle.com/models/google/gemma) can run on your laptop, workstation, or Google Cloud with easy deployment on [Vertex AI](https://console.cloud.google.com/vertex-ai/publishers/google/model-garden/335) and [Google Kubernetes Engine](https://cloud.google.com/kubernetes-engine/docs/integrations/ai-infra) (GKE).
- Optimization across multiple AI hardware platforms ensures industry-leading performance, including [NVIDIA GPUs](https://cloud.google.com/nvidia) and [Google Cloud TPUs](https://cloud.google.com/tpu).
- [Terms of use](https://www.kaggle.com/models/google/gemma/license/consent) permit responsible commercial usage and distribution for all organizations, regardless of size.

## State-of-the-art performance at size

Gemma models share technical and infrastructure components with [Gemini](https://deepmind.google/technologies/gemini/#introduction), our largest and most capable AI model widely available today. This enables Gemma 2B and 7B to achieve best-in-class performance for their sizes compared to other open models. And Gemma models are capable of running directly on a developer laptop or desktop computer. Notably, Gemma surpasses significantly larger models on key benchmarks while adhering to our rigorous standards for safe and responsible outputs. See the [technical report](https://goo.gle/GemmaReport) for details on performance, dataset composition, and modeling methodologies.

## Responsible by design

Gemma is designed with our [AI Principles](https://ai.google.dev/responsible?utm_source=agd&amp;utm_medium=referral&amp;utm_campaign=explore-responsible&amp;utm_content) at the forefront. As part of making Gemma pre-trained models safe and reliable, we used automated techniques to filter out certain personal information and other sensitive data from training sets. Additionally, we used extensive fine-tuning and reinforcement learning from human feedback (RLHF) to align our instruction-tuned models with responsible behaviors. To understand and reduce the risk profile for Gemma models, we conducted robust evaluations including manual red-teaming, automated adversarial testing, and assessments of model capabilities for dangerous activities. These evaluations are outlined in our [Model Card](https://www.kaggle.com/models/google/gemma). <sup>1</sup>

We’re also releasing a new [Responsible Generative AI Toolkit](https://ai.google.dev/responsible?utm_source=agd&amp;utm_medium=referral&amp;utm_campaign=explore-responsible&amp;utm_content) together with Gemma to help developers and researchers prioritize building safe and responsible AI applications. The toolkit includes:

- **Safety classification:** We provide a [novel methodology](https://codelabs.developers.google.com/codelabs/responsible-ai/agile-classifiers) for building robust safety classifiers with minimal examples.
- **Debugging:** A model [debugging tool](https://codelabs.developers.google.com/codelabs/responsible-ai/lit-gemma) helps you investigate Gemma's behavior and address potential issues.
- **Guidance:** You can access best practices for model builders based on Google’s experience in developing and deploying large language models.

## Optimized across frameworks, tools and hardware

You can fine-tune Gemma models on your own data to adapt to specific application needs, such as summarization or retrieval-augmented generation (RAG). Gemma supports a wide variety of tools and systems:

- **Multi-framework tools:** Bring your favorite framework, with reference implementations for inference and fine-tuning across multi-framework Keras 3.0, native PyTorch, JAX, and Hugging Face Transformers.
- **Cross-device compatibility:** Gemma models run across popular device types, including laptop, desktop, IoT, mobile and cloud, enabling broadly accessible AI capabilities.
- **Cutting-edge hardware platforms:** We’ve [partnered with NVIDIA to optimize Gemma for NVIDIA GPUs](https://blogs.nvidia.com/blog/google-gemma-llm-rtx-ai-pc), from data center to the cloud to local RTX AI PCs, ensuring industry-leading performance and integration with cutting-edge technology.
- **Optimized for Google Cloud:** Vertex AI provides a broad MLOps toolset with a range of tuning options and one-click deployment using built-in inference optimizations. Advanced customization is available with fully-managed Vertex AI tools or with self-managed GKE, including deployment to cost-efficient infrastructure across GPU, TPU, and CPU from either platform.

## Free credits for research and development

Gemma is built for the open community of developers and researchers powering AI innovation. You can start working with Gemma today using free access in Kaggle, a free tier for Colab notebooks, and \$300 in credits for first-time Google Cloud users. Researchers can also apply for [Google Cloud credits](https://docs.google.com/forms/d/e/1FAIpQLSe0grG6mRFW6dNF3Rb1h_YvKqUp2GaXiglZBgA2Os5iTLWlcg/viewform) of up to a collective \$500,000 to accelerate their projects.

## Getting started

You can explore more about Gemma and access quickstart guides on [ai.google.dev/gemma](http://ai.google.dev/gemma).

As we continue to expand the Gemma model family, we look forward to introducing new variants for diverse applications. Stay tuned for events and opportunities in the coming weeks to connect, learn and build with Gemma.

We’re excited to see what you create!

Posted in:

- [Developer tools](https://blog.google/innovation-and-ai/technology/developers-tools/)
- [AI Products](https://blog.google/innovation-and-ai/products/)

1

Google adheres to rigorous data filtering practices to ensure fair evaluation. Our models exclude benchmark data from training sets, ensuring the integrity of benchmark comparisons.

## Related stories

 Google DeepMind

### Introducing EmbeddingGemma for Biomedicine

 By Pranav Palleti &amp; Shanfeng Zhang

 Gemini models

### Pushing the frontier of natural conversations with Gemini Live 1 and Gemini Live Duplex 1

 By Slav Petrov &amp; Tara Sainath

 Gemini models

### Gemini Decision 2: A frontier decision model

 By Felix Yu &amp; Sarah McCarthy

 Gemini models

### Accurate, robust transcription for real-world audio

 By Parisa Haghani &amp; Anton Beckerman

 Developer tools

### Try your Google AI Ultra plan in eligible coding agents

 By Seth Odoom &amp; Evan Otero

 Developer tools

### Join Google and Kaggle’s new AI Evaluation Intensive

 By Anant Nawalgaria &amp; Frank Guan

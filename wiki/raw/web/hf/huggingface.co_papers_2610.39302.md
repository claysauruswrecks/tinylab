---
source_url: https://huggingface.co/papers/2610.39302
ingested: 2026-12-28
kind: web-capture
title: "Proving and Improving the Platonic Representation Hypothesis with JEPAs"
sha256: 063593c8c5f4c3723a16e8fa5455d60094241ae516107c37244b6e309e0d6a05
---
[Papers](https://huggingface.co/papers)

# Proving and Improving the Platonic Representation Hypothesis with JEPAs

[#2 Paper of the day](https://huggingface.co/papers/date/2026-10-30)

## Abstract

Joint-embedding predictive architectures trained on aligned multi-modal observations converge to shared representations with far greater efficiency than next-token prediction, demonstrating that positive view design—not scale alone—drives cross-modal alignment.

[thinkingmachines/Inkling-Small](https://huggingface.co/thinkingmachines/Inkling-Small)

Whether models trained on different modalities converge to the same representation of the world is central to AI. The [Platonic Representation Hypothesis](https://huggingface.co/papers?q=Platonic%20Representation%20Hypothesis) (PRH) conjectures that they do as they scale, but without a proof it offers neither a guarantee nor a recipe. We turn the hypothesis into a theorem. First, we prove a Platonic Representation Theorem: [Joint-Embedding Predictive Architectures](https://huggingface.co/papers?q=Joint-Embedding%20Predictive%20Architectures) ([JEPAs](https://huggingface.co/papers?q=JEPAs)) trained separately on any number of modalities learn the same representation up to one rotation whenever their [positive pairs](https://huggingface.co/papers?q=positive%20pairs) are two observations of one scene--[good views](https://huggingface.co/papers?q=good%20views)--and their misalignment is bounded otherwise. Second, we show that [next-token prediction](https://huggingface.co/papers?q=next-token%20prediction) is a JEPA with bad views, parts of a single document, which explains why language models align with vision only through scale. Third, we validate the theory from 145k captions to the texts of 940M web images, and uncover a [scaling law of alignment](https://huggingface.co/papers?q=scaling%20law%20of%20alignment) that predicts unseen runs within seed noise. [Good views](https://huggingface.co/papers?q=Good%20views) need 42 times fewer training samples than [next-token prediction](https://huggingface.co/papers?q=next-token%20prediction) on the same corpus to reach the same alignment, and a 109M-parameter [text JEPA](https://huggingface.co/papers?q=text%20JEPA) aligns with [DINOv2](https://huggingface.co/papers?q=DINOv2) and [CLIP](https://huggingface.co/papers?q=CLIP)'s image encoders better than every language model we evaluated, up to 72B parameters, and than [CLIP](https://huggingface.co/papers?q=CLIP)'s text encoder: [next-token prediction](https://huggingface.co/papers?q=next-token%20prediction) is a remarkably inefficient route to platonic representations. As a showcase, one rotation turns separately trained encoders into an image captioner (CIDEr .838 on COCO). Even that rotation needs no pair: on the latest pair-free benchmark, our [text JEPA](https://huggingface.co/papers?q=text%20JEPA) beats every zero-shot accuracy reported with language models up to 8B parameters, e.g., 64\% against at most 56\% top-5 on ImageNet-100. Positive views, and not scale alone, are thus the lever to build platonic representations.

### Community

Authors here 👋 We prove the Platonic Representation Hypothesis for JEPAs: with good views (two observations of one scene), encoders trained separately on any modalities learn the same representation, up to one rotation.

Next-token prediction is a JEPA with bad views, so LLMs align with vision only through scale. Our 109M good-view text JEPA scores .184 on the PRH benchmark, above Qwen2.5-72B (.154) and Llama-3-70B (.151), and needs 42× fewer samples than next-token prediction on the same texts.

🤗 Demo, caption your own photos and videos (no network trained on image–caption pairs; one rotation fitted on pairs): [https://huggingface.co/spaces/galilai-group/prh\_demo](https://huggingface.co/spaces/galilai-group/prh_demo)

💻 Code: [https://github.com/galilai-group/prh-proof](https://github.com/galilai-group/prh-proof)

This is an automated message from the [ResearchStudio](https://microsoft.github.io/ResearchStudio/) team.

We created an interactive ResearchStudio Reel for this paper. It includes a [visual poster](https://huggingface.co/buckets/researchstudio-bot/trending-paper-reels-live/resolve/published/v1/jobs/d654fd29-8f9a-4d1a-b4dc-574fbf010d97/2610.39302/poster.pptx?download=true), a [video](https://huggingface.co/buckets/researchstudio-bot/trending-paper-reels-live/resolve/published/v1/jobs/d654fd29-8f9a-4d1a-b4dc-574fbf010d97/2610.39302/__downloads__/video.zip?download=true), and a [blog](https://huggingface.co/buckets/researchstudio-bot/trending-paper-reels-live/resolve/published/v1/jobs/d654fd29-8f9a-4d1a-b4dc-574fbf010d97/2610.39302/blog_en.docx?download=true), all available for download in editable formats.

[Open the ResearchStudio Reel →](https://researchstudio.site/r/d654fd29-8f9a-4d1a-b4dc-574fbf010d97)

[Download all files from Hugging Face](https://huggingface.co/buckets/researchstudio-bot/trending-paper-reels-live/resolve/published/v1/jobs/d654fd29-8f9a-4d1a-b4dc-574fbf010d97/2610.39302/__downloads__/all.zip?download=true)

Please give this comment a thumbs up if you find the Reel helpful!

Want to explore or create Reels for more papers? Visit the [ResearchStudio demo](https://researchstudio.site/).

This is an automated message from the [Librarian Bot](https://huggingface.co/librarian-bots). I found the following papers similar to this paper.

The following papers were recommended by the Semantic Scholar API

- [ALPS: Visual State Encoders for World Models](https://huggingface.co/papers/2610.30120) (2026)
- [What Makes Synthetic Hard Negatives Work in Vision-Language Pretraining?](https://huggingface.co/papers/2610.09700) (2026)
- [BindCLIP: One Balanced Coupling For Compositional Vision Language Scoring](https://huggingface.co/papers/2609.23717) (2026)
- [Is a Linear Probe Evidence of a Linear Representation?](https://huggingface.co/papers/2610.22655) (2026)
- [JEPA Learns What the Mask Leaves Unrecoverable](https://huggingface.co/papers/2609.32481) (2026)
- [What Visual Generators Need from Teachers: Rethinking Representation Alignment](https://huggingface.co/papers/2609.34732) (2026)
- [Cross-Modal Forgetting and Transfer in Unified Multimodal Post-Training](https://huggingface.co/papers/2610.23918) (2026)

Please give a thumbs up to this comment if you found it helpful!

If you want recommendations for any Paper on Hugging Face checkout [this](https://huggingface.co/spaces/librarian-bots/recommend_similar_papers) Space

You can directly ask Librarian Bot for paper recommendations by tagging it in a comment: `@librarian-bot recommend`

Get this paper in your agent:

`hf papers read 2610.39302` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 8

[Browse 8 models citing this paper](https://huggingface.co/models?other=arxiv:2610.39302)

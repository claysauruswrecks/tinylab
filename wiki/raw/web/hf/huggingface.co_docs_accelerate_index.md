---
source_url: https://huggingface.co/docs/accelerate/index
ingested: 2026-12-28
kind: web-capture
title: "Accelerate"
sha256: 05a0b8fef25417a5da18b5f8679749a120ce47b1124ccd208dd3e3e7c8f5b9ca
---
Accelerate documentation

Accelerate

#  Accelerate

Accelerate is a library that enables the same PyTorch code to be run across any distributed configuration by adding just four lines of code! In short, training and inference at scale made simple, efficient and adaptable.

```diff
+ from accelerate import Accelerator
+ accelerator = Accelerator()
+ model, optimizer, training_dataloader, scheduler = accelerator.prepare(
+     model, optimizer, training_dataloader, scheduler
+ )
  for batch in training_dataloader:
      optimizer.zero_grad()
      inputs, targets = batch
      inputs = inputs.to(device)
      targets = targets.to(device)
      outputs = model(inputs)
      loss = loss_function(outputs, targets)
+     accelerator.backward(loss)
      optimizer.step()
      scheduler.step()
```
Built on `torch_xla` and `torch.distributed`, Accelerate takes care of the heavy lifting, so you don’t have to write any custom code to adapt to these platforms.
Convert existing codebases to utilize [DeepSpeed](https://huggingface.co/docs/accelerate/usage_guides/deepspeed), perform [fully sharded data parallelism](https://huggingface.co/docs/accelerate/usage_guides/fsdp), and have automatic support for mixed-precision training!

> To get a better idea of this process, make sure to check out the [Tutorials](https://huggingface.co/docs/accelerate/basic_tutorials/overview)!

This code can then be launched on any system through Accelerate’s CLI interface:

`accelerate launch {my_script.py}`
[Tutorials Learn the basics and become familiar with using Accelerate. Start here if you are using Accelerate for the first time!](https://huggingface.co/docs/accelerate/basic_tutorials/overview)

[How-to guides Practical guides to help you achieve a specific goal. Take a look at these guides to learn how to use Accelerate to solve real-world problems.](https://huggingface.co/docs/accelerate/usage_guides/explore)

[Conceptual guides High-level explanations for building a better understanding of important topics such as avoiding subtle nuances and pitfalls in distributed training and DeepSpeed.](https://huggingface.co/docs/accelerate/concept_guides/gradient_synchronization)

[Reference Technical descriptions of how Accelerate classes and methods work.](https://huggingface.co/docs/accelerate/package_reference/accelerator)

[Update on GitHub](https://github.com/huggingface/accelerate/blob/main/docs/source/index.md)

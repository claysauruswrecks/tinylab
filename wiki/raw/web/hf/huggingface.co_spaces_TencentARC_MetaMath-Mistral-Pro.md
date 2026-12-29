---
source_url: https://huggingface.co/spaces/TencentARC/MetaMath-Mistral-Pro
ingested: 2026-12-28
kind: web-capture
title: "MetaMath Mistral Pro"
sha256: f89589141dbac7045d26b43f1170d0a113509ccb2a31e189a3d29d3c241420b3
---
# runtime error

## ension.py:31: UserWarning: The installed version of bitsandbytes was compiled without GPU support. 8-bit optimizers, 8-bit multiplication, and GPU quantization are unavailable. warn("The installed version of bitsandbytes was compiled without GPU support. " /usr/local/lib/python3.10/site-packages/bitsandbytes/libbitsandbytes\_cpu.so: undefined symbol: cadam32bit\_grad\_fp32 ↑ Those bitsandbytes warnings are expected on ZeroGPU ↑ Downloading shards: 0%| | 0/4 \[00:00\<?, ?it/s\]\[A Downloading shards: 25%|██▌ | 1/4 \[00:06\<00:18, 6.11s/it\]\[A Downloading shards: 50%|█████ | 2/4 \[00:14\<00:14, 7.41s/it\]\[A Downloading shards: 75%|███████▌ | 3/4 \[00:22\<00:07, 7.74s/it\]\[A Downloading shards: 100%|██████████| 4/4 \[00:28\<00:00, 7.19s/it\]\[A Downloading shards: 100%|██████████| 4/4 \[00:28\<00:00, 7.23s/it\] Loading checkpoint shards: 0%| | 0/4 \[00:00\<?, ?it/s\]\[A Loading checkpoint shards: 25%|██▌ | 1/4 \[00:02\<00:08, 2.92s/it\]\[A Loading checkpoint shards: 50%|█████ | 2/4 \[00:05\<00:05, 2.99s/it\]\[A Loading checkpoint shards: 75%|███████▌ | 3/4 \[00:08\<00:02, 2.89s/it\]\[A Loading checkpoint shards: 100%|██████████| 4/4 \[00:11\<00:00, 2.70s/it\]\[A Loading checkpoint shards: 100%|██████████| 4/4 \[00:11\<00:00, 2.78s/it\] Traceback (most recent call last): File "/home/user/app/app.py", line 52, in \<module> def instruct(instruction, max\_token\_output=1024): File "/usr/local/lib/python3.10/site-packages/spaces/zero/decorator.py", line 79, in GPU return \_GPU(task, duration) File "/usr/local/lib/python3.10/site-packages/spaces/zero/decorator.py", line 111, in \_GPU client.startup\_report() File "/usr/local/lib/python3.10/site-packages/spaces/zero/client.py", line 44, in startup\_report raise RuntimeError("Error while initializing ZeroGPU: Unknown") RuntimeError: Error while initializing ZeroGPU: Unknown

Container logs:

Fetching error logs...

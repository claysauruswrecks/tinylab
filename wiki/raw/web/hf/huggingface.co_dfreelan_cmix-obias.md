---
source_url: https://huggingface.co/dfreelan/cmix-obias
ingested: 2026-12-28
kind: web-capture
title: "dfreelan/cmix-obias"
sha256: b2819f6fdb6c5d0ae0701f9fc301bde957b10358594c391ee6cf851e33a85632
---
# 
		
	
	
		cmix-obias — Hutter Prize submission (enwik9)

Source code, build system, and artifacts of record for the **cmix-obias**
enwik9 submission. cmix-obias is a fork of
[cmix-lex](https://github.com/blahem/cmix-lex) (Ibrahim Marcouch, GPL), itself
built on fx2-cmix / cmix / cmix-hp / PAQ / PHDA9. License: **GPL-3.0** (per
upstream). New in this work: a ~~+76% CPU speed campaign (~~15 composed
optimizations, no update-skipping), a 256-cell byte-LSTM mixer funded by that
headroom, the "bitlstm32" offline-trained fp16 correction head (23,002 B
weights), the "obias" PPMd output-prior on the byte-LSTM (compiled gate
g=0.15), and single-build PGO+LTO packaging.

## 
		
	
	
		Layout

- `cmix-obias/` — full documented source snapshot of record
(git 60c499e, branch obias-lstm-prior), incl. `LICENSE`, `makefile`,
build scripts, `dictionary/`, the bitlstm32 head weights
(`models/bitlstm32/refit_golden256_fp16.blob`), and the exact PGO profile
of record (`pgo_data_asbuilt/default.profdata`) for bit-exact rebuilds
- `artifacts_asbuilt/` — as-built compressor binary of record
(`cmix`, md5 b170f2d61b89f8367edd3d4efba3139f) + preprocessor outputs
- `BUILD.md` — toolchain (clang 17.0.6, UPX 5.1.1), PGO+LTO build steps,
roundtrip verification recipe, and a \~3 s CPU reciprocal-estimate-table
self-check (`cmix-obias/tools/estprobe.c`)
- `SUBMISSION.md` — the algorithmic-ideas document
- `MANIFEST.txt` — md5 manifest of everything above
- `final/` — (added on run completion) the submitted `archive9` and `cmix`

## 
		
	
	
		Reproducibility envelope

Built on Ubuntu 22.04 (glibc 2.35), -march=znver2. The full enwik9 decode of
the submitted `archive9` was verified byte-identical on the Zen 2 build
machine (md5 `e206c3450ac99950df65bf70ef61a12d`). The only
microarchitecture-dependent behaviour is the rcpps/rsqrtps estimate-table
lookup, which is estprobe-hash-identical on Zen 2 and Zen 5 (Zen 3/4 sit
between them and use the same tables). On a glibc mismatch the binary fails
loudly at load rather than misdecoding; on glibc >= 2.41 rebuild from source
with the shipped PGO profile and it self-round-trips.

[NEW](https://huggingface.co/docs/inference-providers)

[🙋 Ask for provider support](<https://huggingface.co/spaces/huggingface/InferenceSupport/discussions/new?title=dfreelan/cmix-obias&description=React%20to%20this%20comment%20with%20an%20emoji%20to%20vote%20for%20%5Bdfreelan%2Fcmix-obias%5D(%2Fdfreelan%2Fcmix-obias)%20to%20be%20supported%20by%20Inference%20Providers.%0A%0A(optional)%20Which%20providers%20are%20you%20interested%20in%3F%20(Novita%2C%20Hyperbolic%2C%20Together%E2%80%A6)%0A>)

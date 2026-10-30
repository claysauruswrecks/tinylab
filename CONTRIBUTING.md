# Contributing to Little Machines

Thank you for your interest in contributing to the Little Machines research program.

## Quick Start

```bash
uv sync --extra dev
cd m2r
make help
```

## Architecture Overview

Little Machines is a collection of ML projects focused on **tiny language models** (<10M parameters) trained on **CPU-only** hardware. The flagship project is **M2R** — a causal language model designed to study collapse-to-repetition failure modes in small transformers.

### Project Structure

```
littlemachines/
├── m2r/                    # Main ML package
│   ├── config.py           # Model/Data/Training configs
│   ├── model/              # Model architectures (v0, fastsimcot, simcot, etc.)
│   ├── train/              # Training loop and CLI
│   ├── data/               # Tokenizers, datasets, special tokens
│   ├── bench/              # Benchmark suites and runners
│   ├── infer.py            # Inference utilities
│   ├── api_server.py       # OpenAI-compatible API server
│   ├── scripts/            # Helper scripts
│   └── tests/              # Unit tests
├── scripts/                # Training experiment scripts (v1+++ series)
├── wiki/                   # Documentation (concepts + entities)
├── docs/                   # Research documents
├── LICENSE
└── README.md
```

## Development Workflow

1. **Create a branch**: `git checkout -b feature/my-change`
2. **Make changes**: Edit code in `m2r/` or `scripts/`
3. **Run tests**: `cd m2r && uv run pytest tests/`
4. **Train locally**: `make train-fast` (10M token sweep)
5. **Commit**: Write clear commit messages referencing experiment slugs
6. **Push and open PR**

## Training Experiments

All training experiments are in `scripts/`. Each script documents:
- What it tests
- Why it matters
- How to reproduce with local or HuggingFace data
- Results and conclusions

To run an experiment:
```bash
python scripts/train_fastsimcot_v43.py
```

To use Nemotron HuggingFace datasets:
```python
from scripts.train_base import build_cmd_hf
cmd = build_cmd_hf(dataset_type="pretrain", data_file=None)
```

## Wiki Documentation

The `wiki/` directory contains the project knowledge base:
- **concepts/** — Technical concepts, architectures, algorithms
- **entities/** — External datasets, papers, tools, people

Use `[[wikilinks]]` to cross-reference pages. The index at `wiki/index.md` lists all pages.

## Code Style

- Python 3.11+
- Use `uv` for environment management
- No GPU unless explicitly requested — all code must run on CPU
- One training run at a time (to avoid L3 cache thrashing)

## Research Philosophy

We study **tiny models** because:
1. They run on any hardware (no GPU needed)
2. Experiments are fast and reproducible
3. Collapse-to-repetition is a fundamental failure mode that scales
4. CPU-native training is the future of affordable AI

## License

All code is MIT licensed. See [LICENSE](LICENSE) for details.

## Contact

Join the discussion in the `#general` channel on Discord.

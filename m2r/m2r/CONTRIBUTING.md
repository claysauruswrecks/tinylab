# Contributing to M2R

Thank you for your interest in contributing to M2R! This document outlines the
contribution process and coding standards for this project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/<username>/m2r.git`
3. Install development dependencies: `uv sync --extra dev`
4. Create a branch: `git checkout -b feature/your-feature-name`

## Development Workflow

### Setting up the environment

```bash
# Install the package in editable mode with dev dependencies
uv sync --extra dev

# Verify the installation
python -c "import m2r; print(m2r.__version__)"
```

### Running tests

All tests use pytest. Run the full suite:

```bash
pytest
```

Run a specific test file:

```bash
pytest tests/test_model.py
```

Run with verbose output:

```bash
pytest -v
```

## Coding Standards

### Python style

- **Python 3.11+** — use modern type hints, `match` statements, and f-strings
- **Type hints** — all public functions and methods must have type annotations
- **Docstrings** — Google-style docstrings for all public classes and functions
- **Imports** — standard library first, then third-party, then local imports (alphabetical within groups)

### Code organization

- One logical concept per file
- Keep files under 300 lines when possible
- Group related functions into modules
- Place tests alongside source in a `tests/` directory

### Naming conventions

- `snake_case` for functions, variables, and module names
- `PascalCase` for classes
- `UPPER_SNAKE_CASE` for constants
- Prefix private internals with `_`

## Adding Tests

Every new feature or bugfix must include tests. Test requirements:

1. **Unit tests** — Test individual functions and methods in isolation
2. **Integration tests** — Test that components work together correctly
3. **Edge cases** — Test boundary conditions (empty inputs, large inputs, etc.)

### Test structure

```python
import pytest
import torch
from m2r.config import ModelConfig
from m2r.model.core import Model


class TestModelForward:
    """Tests for Model forward pass."""

    def test_forward_pass(self):
        """Basic forward pass produces expected output shape."""
        cfg = ModelConfig()
        model = Model(cfg)
        batch, seq = 1, 32
        idx = torch.randint(0, cfg.vocab_size, (batch, seq))
        mask = torch.tril(torch.ones(seq, seq)).unsqueeze(0)
        output = model.body(idx, mask)
        assert output.shape == (batch, seq, cfg.d_model)

    def test_loss_computation(self):
        """Loss is a scalar and decreases with training."""
        cfg = ModelConfig()
        model = Model(cfg)
        batch, seq = 2, 16
        idx = torch.randint(0, cfg.vocab_size, (batch, seq))
        mask = torch.tril(torch.ones(seq, seq)).unsqueeze(0)
        loss = model.loss(idx, idx, mask)
        assert loss.dim() == 0  # scalar
        assert loss.item() > 0  # positive loss
```

### Test requirements

- All new code must have ≥80% test coverage
- Tests must pass on Python 3.11 and 3.12
- Tests must not require network access or external APIs
- Tests must be deterministic (no randomness without fixed seeds)

## Pull Request Process

1. **Describe your changes** — Include a clear summary of what changed and why
2. **Link related issues** — Reference any issues your PR addresses
3. **Include tests** — New features need tests; bugfixes need regression tests
4. **Update documentation** — Update docstrings and README as needed
5. **Keep PRs focused** — One feature or fix per PR

### PR checklist

- [ ] Code follows the project's coding standards
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No debug prints or commented-out code
- [ ] No API keys, tokens, or secrets in the code

## Reporting Bugs

Use the issue tracker to report bugs. Include:

- A clear description of the bug
- Steps to reproduce
- Expected vs. actual behavior
- Your Python version and OS
- Relevant error messages or stack traces

## Feature Requests

Feature requests are welcome! Please describe:

- The problem you're trying to solve
- Why it matters for M2R's use case
- Any suggested approach (optional)

## License

By contributing to M2R, you agree that your contributions will be licensed
under the same MIT License that covers the project.

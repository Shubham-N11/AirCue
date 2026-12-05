# Contributing

AirCue targets Windows 10/11, 64-bit, Python 3.11+.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Required checks

Run these before every pull request:

```powershell
python -m pytest -q
python -m ruff check src tests
python -m mypy src
```

Tests must not require a camera or a running PowerPoint instance. Use synthetic
landmarks, fake frame sources, and fake presentation adapters. Manual checks are
recorded under `tests/manual/` or `docs/` with the hardware and software used.

## Scope and behavior

The OpenSpec specs under `openspec/specs/` are the behavioral contract. The
archived change at
`openspec/changes/archive/2026-12-05-establish-aircue-gesture-navigation/`
records its design and history. Do not add gesture vocabulary, states, transitions, or
presentation commands without updating the relevant spec and design first.

Performance and reliability claims require recorded measurements. Do not
describe a proposed target as verified.

## Licensing

AirCue is released under the MIT License (see `LICENSE`). By contributing, you
agree that your contribution is licensed under the same terms. Do not add
third-party code, models, or fixtures unless their license permits
redistribution and the terms are recorded.

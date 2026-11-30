# Contributing to ATTAM / VCCS

Thanks for wanting to look under the hood. This repository is the VCCS component
of Project-ATTAM, so the
most useful contributions are the ones that make the ideas clearer or the code
more obviously correct.

## What this project values

- **Clarity over cleverness.** If a reviewer cannot follow the argument, the
 argument is not finished.
- **Physical honesty.** State the assumptions, the bounds, and the failure modes.
 Do not hide a heuristic inside a claim of a guarantee.
- **Reproducibility.** Any new result should come with a way to reproduce it
 (a test, a demo, or a script).

## Ground rules

1. Keep the four architectural bounds intact: bounded active region, sublinear
 memory, deferred/gated writes, and Guardian feasibility filtering. Changes
 that remove a bound change the project's claims and must be discussed first.
2. The Python model in `python/vccs/` is the executable specification. If you
 change behaviour, change the model and its tests together.
3. Firmware code must build without the HAL for the portable core; keep
 HAL-specific code isolated in `firmware/src/main.cpp` and the linker script.

## Development

```bash
# Python
cd python
python -m pip install -e .
python -m pytest -q

# Firmware (host-side compile check of the portable core)
cd firmware
make test
```

## Pull requests

- Open an issue first for anything that changes the architecture or the claims.
- Keep commits focused; explain *why* in the message.
- Add or update tests for behavioural changes.

By contributing you agree that your contributions are licensed under the
PolyForm Noncommercial License 1.0.0 in [LICENSE](LICENSE).
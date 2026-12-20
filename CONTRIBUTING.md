# Contributing

Thanks for taking an interest in RepoReady. The project is small and early, so focused improvements are especially useful.

## Before making a change

- Open an issue to discuss larger changes or new checks.
- For a small bug fix, a pull request is fine on its own.
- Keep the tool dependency-free at runtime unless there is a strong reason otherwise.

## Development setup

Use Python 3.10 or newer:

```bash
python -m pip install -e ".[test]"
pytest
```

## Pull requests

- Explain the problem your change solves.
- Add or update tests when behavior changes.
- Keep output understandable and avoid reporting speculative problems as errors.
- Update the README if you add or change a command or check.

By submitting a contribution, you agree that it may be distributed under the project's MIT license.

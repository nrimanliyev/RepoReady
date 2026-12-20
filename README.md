# RepoReady

A small, dependency-free command-line tool that checks a project directory for common open-source documentation and setup gaps.

RepoReady is meant to catch easy-to-miss things that make a repository harder to understand or contribute to, such as a missing README, no license, absent contribution guidance, or broken local links in Markdown files.

> **Project status:** early prototype. The checks are intentionally simple and are not a formal quality, security, or license-compliance audit.

## What it checks

- Whether the project has a README.
- Whether the README has a clear heading and a setup or usage section.
- Whether a license file is present.
- Whether contribution guidance, a `.gitignore`, and a code of conduct are present.
- Whether relative links in Markdown files point to files or folders that exist inside the repository.

Findings are grouped as **errors**, **warnings**, and **suggestions**. The checks are deliberately conservative: a finding is a prompt for a maintainer to review, not proof that a project is bad.

## Requirements

- Python 3.10 or newer.
- No runtime third-party dependencies.

## Installation

From the project directory, install it in editable mode:

```bash
python -m pip install -e .
```

Or run it without installing:

```bash
python -m repo_ready /path/to/your/project
```

## Usage

Scan the current directory:

```bash
repo-ready .
```

Scan another project and return JSON:

```bash
repo-ready ~/code/my-project --format json
```

Treat warnings as a failing result in automation:

```bash
repo-ready . --strict
```

Exit codes:

- `0`: no errors were found (warnings may still exist unless `--strict` is used).
- `1`: an error was found, or strict mode found a warning.
- `2`: the supplied path does not exist or is not a directory.

## Development

Clone the repository, then install the test extra:

```bash
python -m pip install -e ".[test]"
pytest
```

The project uses the Python standard library at runtime. Tests use `pytest`.

## Limitations

- Markdown link checking handles ordinary inline links; it is not a complete Markdown parser.
- Remote links are not requested, so the tool does not tell you whether a website is currently reachable.
- The presence of a license file does not mean its contents are valid or compatible with another project.
- The tool does not inspect source-code quality, vulnerabilities, package health, or project popularity.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).

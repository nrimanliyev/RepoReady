"""Repository checks used by the RepoReady command-line interface."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".tox",
    "dist",
    "build",
}
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Finding:
    """One actionable observation about a repository."""

    severity: str
    check: str
    message: str
    path: str | None = None
    line: int | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _has_file(root: Path, names: tuple[str, ...]) -> bool:
    return any((root / name).is_file() for name in names)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def _markdown_files(root: Path):
    for path in root.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def _check_markdown_links(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for markdown_file in _markdown_files(root):
        text = _read_text(markdown_file)
        for line_number, line in enumerate(text.splitlines(), start=1):
            for match in MARKDOWN_LINK_RE.finditer(line):
                raw_target = match.group(1).strip()
                if raw_target.startswith("<") and raw_target.endswith(">"):
                    raw_target = raw_target[1:-1].strip()
                target = raw_target.split(maxsplit=1)[0] if raw_target else ""
                parsed = urlparse(target)
                if parsed.scheme or target.startswith("//") or target.startswith("#"):
                    continue
                path_part = unquote(parsed.path)
                if not path_part:
                    continue
                resolved = (markdown_file.parent / path_part).resolve()
                try:
                    resolved.relative_to(root.resolve())
                except ValueError:
                    findings.append(
                        Finding(
                            "warning",
                            "markdown-link-outside-repository",
                            f"Link points outside the repository: {raw_target}",
                            markdown_file.relative_to(root).as_posix(),
                            line_number,
                        )
                    )
                    continue
                if not resolved.exists():
                    findings.append(
                        Finding(
                            "warning",
                            "broken-markdown-link",
                            f"Local Markdown link does not exist: {raw_target}",
                            markdown_file.relative_to(root).as_posix(),
                            line_number,
                        )
                    )
    return findings


def scan_repository(root: str | Path) -> list[Finding]:
    """Run practical starter checks against a repository directory."""
    root_path = Path(root).expanduser().resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Repository path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root_path}")

    findings: list[Finding] = []

    readme = next(
        (root_path / name for name in ("README.md", "README.rst", "README.txt") if (root_path / name).is_file()),
        None,
    )
    if readme is None:
        findings.append(Finding("error", "readme-present", "Add a README file explaining what the project does."))
    else:
        content = _read_text(readme)
        headings = [heading.casefold() for heading in HEADING_RE.findall(content)]
        if not headings:
            findings.append(Finding("warning", "readme-heading", "Give the README a clear project heading.", readme.name))
        if not any("install" in heading or "getting started" in heading or "usage" in heading for heading in headings):
            findings.append(Finding("warning", "readme-setup", "Add an Installation, Getting started, or Usage section.", readme.name))
        if not any("contribut" in heading for heading in headings):
            findings.append(Finding("info", "readme-contributing", "Consider explaining how people can contribute.", readme.name))

    if not _has_file(root_path, ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md")):
        findings.append(Finding("warning", "license-present", "Add a LICENSE file so people know how they may use the project."))

    if not _has_file(root_path, ("CONTRIBUTING.md", "CONTRIBUTING.rst")):
        findings.append(Finding("info", "contributing-guide", "Consider adding a CONTRIBUTING guide for new contributors."))

    if not (root_path / ".gitignore").is_file():
        findings.append(Finding("info", "gitignore-present", "Add a .gitignore to keep generated and local files out of Git."))

    if not _has_file(root_path, ("CODE_OF_CONDUCT.md", "CODE_OF_CONDUCT.rst")):
        findings.append(Finding("info", "code-of-conduct", "Consider adding a code of conduct for community contributions."))

    findings.extend(_check_markdown_links(root_path))
    return findings

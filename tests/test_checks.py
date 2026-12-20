from pathlib import Path

import pytest

from repo_ready.checks import scan_repository
from repo_ready.cli import main


def test_reports_missing_readme_and_license(tmp_path: Path) -> None:
    findings = scan_repository(tmp_path)
    checks = {finding.check for finding in findings}
    assert "readme-present" in checks
    assert "license-present" in checks


def test_clean_minimal_project_has_no_findings(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "# Demo\n\n## Installation\n\nRun it.\n\n## Contributing\n\nSend a pull request.\n",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("Contributions welcome.\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (tmp_path / "CODE_OF_CONDUCT.md").write_text("Be respectful.\n", encoding="utf-8")

    assert scan_repository(tmp_path) == []


def test_finds_broken_relative_markdown_link(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n\n[Guide](docs/missing.md)\n", encoding="utf-8")
    findings = scan_repository(tmp_path)
    broken = [finding for finding in findings if finding.check == "broken-markdown-link"]
    assert len(broken) == 1
    assert broken[0].line == 3


def test_ignores_external_markdown_links(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("[Website](https://example.com)\n", encoding="utf-8")
    findings = scan_repository(tmp_path)
    assert not any(finding.check == "broken-markdown-link" for finding in findings)


def test_strict_mode_fails_on_warnings(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    assert main([str(tmp_path), "--strict"]) == 1


def test_missing_path_returns_two(tmp_path: Path) -> None:
    assert main([str(tmp_path / "does-not-exist")]) == 2


def test_json_output(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    assert main([str(tmp_path), "--format", "json"]) == 0
    assert '"check": "license-present"' in capsys.readouterr().out

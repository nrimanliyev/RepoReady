"""Command-line interface for RepoReady."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .checks import scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-ready",
        description="Check a project repository for common documentation and setup gaps.",
    )
    parser.add_argument("path", nargs="?", default=".", help="repository directory to inspect (default: current directory)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="output format (default: text)")
    parser.add_argument("--strict", action="store_true", help="return exit code 1 for warnings as well as errors")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        findings = scan_repository(Path(args.path))
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"repo-ready: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    elif not findings:
        print("RepoReady found no issues in its starter checks.")
    else:
        counts = {severity: sum(item.severity == severity for item in findings) for severity in ("error", "warning", "info")}
        print(f"RepoReady scanned: {Path(args.path).resolve()}")
        print(f"Findings: {counts['error']} error(s), {counts['warning']} warning(s), {counts['info']} suggestion(s)\n")
        for finding in findings:
            location = ""
            if finding.path:
                location = f" ({finding.path}"
                if finding.line is not None:
                    location += f":{finding.line}"
                location += ")"
            print(f"[{finding.severity.upper()}] {finding.message}{location}")

    has_error = any(item.severity == "error" for item in findings)
    has_warning = any(item.severity == "warning" for item in findings)
    if has_error or (args.strict and has_warning):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

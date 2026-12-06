#!/usr/bin/env python3
"""Create structured, deduplicated GitHub issues from a JSON backlog via `gh`."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def load_backlog(path: Path) -> list[dict[str, Any]]:
    """Load and validate issue definitions from a JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        msg = f"Backlog file {path} must contain a JSON array of issue objects."
        raise TypeError(msg)
    for idx, item in enumerate(data):
        if not isinstance(item, dict) or not item.get("title") or not item.get("body"):
            msg = f"Backlog entry #{idx} must be an object with non-empty 'title' and 'body'."
            raise ValueError(msg)
    return data


def list_existing_titles(repo: str) -> set[str]:
    """Fetch normalized titles of all existing (open + closed) issues in `repo`."""
    proc = subprocess.run(
        [
            "gh",
            "issue",
            "list",
            "--repo",
            repo,
            "--state",
            "all",
            "--limit",
            "200",
            "--json",
            "title",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    items = json.loads(proc.stdout or "[]")
    return {item["title"].strip().lower() for item in items if item.get("title")}


def plan_issues(
    backlog: list[dict[str, Any]],
    existing_titles: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Split backlog into new issues to create and skipped duplicate titles."""
    to_create: list[dict[str, Any]] = []
    skipped: list[str] = []
    seen = set(existing_titles)
    for item in backlog:
        norm = item["title"].strip().lower()
        if norm in seen:
            skipped.append(item["title"])
            continue
        seen.add(norm)
        to_create.append(item)
    return to_create, skipped


def create_issue(repo: str, item: dict[str, Any]) -> str:
    """Create a single GitHub issue via `gh issue create` and return its URL."""
    cmd = [
        "gh",
        "issue",
        "create",
        "--repo",
        repo,
        "--title",
        item["title"],
        "--body",
        item["body"],
    ]
    for label in item.get("labels", []):
        cmd.extend(["--label", str(label)])
    proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return proc.stdout.strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default="Theankitmishra/aiml-engineer", help="Target owner/repo")
    parser.add_argument(
        "--backlog",
        type=Path,
        default=Path(__file__).with_name("issues_backlog.json"),
        help="Path to JSON backlog file",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually create issues on GitHub (defaults to dry-run)",
    )
    args = parser.parse_args(argv)

    backlog = load_backlog(args.backlog)
    existing = list_existing_titles(args.repo)
    to_create, skipped = plan_issues(backlog, existing)

    for title in skipped:
        print(f"[skip-existing] {title}")

    if not to_create:
        print("No new issues to create.")
        return 0

    for item in to_create:
        labels = ", ".join(item.get("labels", []))
        if not args.apply:
            print(f"[dry-run] Would create: {item['title']} (labels: {labels})")
            continue
        url = create_issue(args.repo, item)
        print(f"[created] {item['title']} -> {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

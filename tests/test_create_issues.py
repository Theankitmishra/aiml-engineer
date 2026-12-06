"""Unit tests for agent_tools/create_issues.py."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agent_tools.create_issues import load_backlog, plan_issues


def test_load_backlog_validates_entries(tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    path.write_text(
        json.dumps([{"title": "Test issue", "body": "Details", "labels": ["help wanted"]}]),
        encoding="utf-8",
    )
    items = load_backlog(path)
    assert len(items) == 1
    assert items[0]["title"] == "Test issue"


def test_load_backlog_rejects_missing_body(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text(json.dumps([{"title": "Missing body"}]), encoding="utf-8")
    with pytest.raises(ValueError, match="non-empty 'title' and 'body'"):
        load_backlog(path)


def test_plan_issues_deduplicates_existing_and_internal_duplicates() -> None:
    backlog = [
        {"title": "Existing Issue", "body": "Already on GitHub"},
        {"title": "New Issue", "body": "First copy"},
        {"title": "  new issue  ", "body": "Duplicate copy"},
    ]
    to_create, skipped = plan_issues(backlog, existing_titles={"existing issue"})
    assert [i["title"] for i in to_create] == ["New Issue"]
    assert skipped == ["Existing Issue", "  new issue  "]

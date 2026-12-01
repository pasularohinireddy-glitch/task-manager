"""Tests for the taskmgr CLI and storage."""

from __future__ import annotations

from pathlib import Path

import pytest

from taskmgr.cli import main


def test_add_and_list_tasks(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    assert main(["--db", str(db), "add", "Write tests", "--due", "2026-12-16", "--priority", "high"]) == 0
    assert main(["--db", str(db), "list"]) == 0

    out = capsys.readouterr().out
    assert "Added #1: Write tests" in out
    assert "Write tests" in out
    assert "2026-12-16" in out
    assert "high" in out


def test_filter_by_status(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Draft README"])
    main(["--db", str(db), "add", "Push to GitHub"])
    main(["--db", str(db), "done", "1"])
    capsys.readouterr()

    assert main(["--db", str(db), "list", "--status", "done"]) == 0
    done_out = capsys.readouterr().out
    assert "Draft README" in done_out
    assert "Push to GitHub" not in done_out

    assert main(["--db", str(db), "list", "--status", "todo"]) == 0
    todo_out = capsys.readouterr().out
    assert "Push to GitHub" in todo_out
    assert "Draft README" not in todo_out


def test_filter_by_due_date(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Early task", "--due", "2026-12-10"])
    main(["--db", str(db), "add", "Capstone due", "--due", "2026-12-16"])
    capsys.readouterr()

    assert main(["--db", str(db), "list", "--due", "2026-12-16"]) == 0
    exact_out = capsys.readouterr().out
    assert "Capstone due" in exact_out
    assert "Early task" not in exact_out

    assert main(["--db", str(db), "list", "--due-before", "2026-12-12"]) == 0
    before_out = capsys.readouterr().out
    assert "Early task" in before_out
    assert "Capstone due" not in before_out


def test_update_status_and_delete(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Review PR"])
    assert main(["--db", str(db), "status", "1", "in-progress"]) == 0
    assert main(["--db", str(db), "delete", "1"]) == 0
    capsys.readouterr()

    assert main(["--db", str(db), "list"]) == 0
    assert "No tasks found." in capsys.readouterr().out


def test_missing_task_returns_nonzero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db = tmp_path / "tasks.json"

    assert main(["--db", str(db), "done", "99"]) == 1
    assert "not found" in capsys.readouterr().err.lower()

"""JSON-backed task storage and filtering helpers."""

from __future__ import annotations

import json
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

VALID_STATUSES = ("todo", "in-progress", "done")
VALID_PRIORITIES = ("low", "medium", "high")


def get_default_db_path() -> Path:
    """Return the default task store path, honoring TASKMGR_DB if set."""
    env_path = os.environ.get("TASKMGR_DB")
    if env_path:
        return Path(env_path)
    return Path.home() / ".taskmgr" / "tasks.json"


def parse_due_date(value: str) -> str:
    """Validate and normalize a YYYY-MM-DD date string."""
    return date.fromisoformat(value).isoformat()


def load_tasks(db_path: Path) -> list[dict[str, Any]]:
    """Load tasks from the JSON store, returning an empty list if missing."""
    if not db_path.exists():
        return []
    raw = db_path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {db_path}")
    return data


def save_tasks(db_path: Path, tasks: list[dict[str, Any]]) -> None:
    """Persist tasks atomically to the JSON store."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def add_task(
    db_path: Path,
    title: str,
    due: str | None = None,
    priority: str = "medium",
) -> dict[str, Any]:
    """Create and persist a new task."""
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Task title cannot be empty.")
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of {VALID_PRIORITIES}.")
    normalized_due = parse_due_date(due) if due else None

    tasks = load_tasks(db_path)
    next_id = max((t["id"] for t in tasks), default=0) + 1
    task = {
        "id": next_id,
        "title": clean_title,
        "status": "todo",
        "due": normalized_due,
        "priority": priority,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tasks.append(task)
    save_tasks(db_path, tasks)
    return task


def filter_tasks(
    tasks: list[dict[str, Any]],
    status: str | None = None,
    due: str | None = None,
    due_before: str | None = None,
) -> list[dict[str, Any]]:
    """Filter tasks by status, exact due date, and/or due-before date."""
    result = tasks
    if status is not None:
        if status not in VALID_STATUSES:
            raise ValueError(f"Status must be one of {VALID_STATUSES}.")
        result = [t for t in result if t.get("status") == status]
    if due is not None:
        target = parse_due_date(due)
        result = [t for t in result if t.get("due") == target]
    if due_before is not None:
        cutoff = parse_due_date(due_before)
        result = [t for t in result if t.get("due") and t["due"] <= cutoff]
    return result


def update_task_status(db_path: Path, task_id: int, status: str) -> dict[str, Any]:
    """Update the status of an existing task by ID."""
    if status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of {VALID_STATUSES}.")
    tasks = load_tasks(db_path)
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = status
            save_tasks(db_path, tasks)
            return task
    raise KeyError(f"Task #{task_id} not found.")


def delete_task(db_path: Path, task_id: int) -> dict[str, Any]:
    """Remove a task by ID and return the deleted task."""
    tasks = load_tasks(db_path)
    for idx, task in enumerate(tasks):
        if task["id"] == task_id:
            removed = tasks.pop(idx)
            save_tasks(db_path, tasks)
            return removed
    raise KeyError(f"Task #{task_id} not found.")

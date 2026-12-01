"""Argparse CLI for taskmgr."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from taskmgr import __version__
from taskmgr.storage import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    add_task,
    delete_task,
    filter_tasks,
    get_default_db_path,
    load_tasks,
    parse_due_date,
    update_task_status,
)


def _valid_date(value: str) -> str:
    try:
        return parse_due_date(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Invalid date '{value}'. Expected YYYY-MM-DD."
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level argument parser and subcommands."""
    parser = argparse.ArgumentParser(
        prog="taskmgr",
        description="A lightweight command-line task manager.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Path to the JSON task store (default: ~/.taskmgr/tasks.json or $TASKMGR_DB).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Add a new task.")
    add_p.add_argument("title", help="Short description of the task.")
    add_p.add_argument(
        "--due",
        type=_valid_date,
        default=None,
        help="Optional due date in YYYY-MM-DD format.",
    )
    add_p.add_argument(
        "--priority",
        choices=VALID_PRIORITIES,
        default="medium",
        help="Task priority (default: medium).",
    )

    list_p = subparsers.add_parser("list", help="List tasks with optional filters.")
    list_p.add_argument(
        "--status",
        choices=VALID_STATUSES,
        default=None,
        help="Filter by task status.",
    )
    list_p.add_argument(
        "--due",
        type=_valid_date,
        default=None,
        help="Filter by exact due date (YYYY-MM-DD).",
    )
    list_p.add_argument(
        "--due-before",
        type=_valid_date,
        default=None,
        help="Filter tasks due on or before YYYY-MM-DD.",
    )

    done_p = subparsers.add_parser("done", help="Mark a task as done.")
    done_p.add_argument("id", type=int, help="Task ID.")

    status_p = subparsers.add_parser("status", help="Update a task's status.")
    status_p.add_argument("id", type=int, help="Task ID.")
    status_p.add_argument("value", choices=VALID_STATUSES, help="New status.")

    del_p = subparsers.add_parser("delete", help="Delete a task.")
    del_p.add_argument("id", type=int, help="Task ID.")

    return parser


def format_tasks(tasks: list[dict]) -> str:
    """Format tasks into a readable plain-text table."""
    if not tasks:
        return "No tasks found."
    header = f"{'ID':<4} {'STATUS':<12} {'DUE':<12} {'PRIORITY':<8} TITLE"
    lines = [header, "-" * len(header)]
    for t in tasks:
        due = t.get("due") or "-"
        lines.append(
            f"{t['id']:<4} {t['status']:<12} {due:<12} {t['priority']:<8} {t['title']}"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an exit status code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    db_path: Path = args.db if args.db is not None else get_default_db_path()

    try:
        if args.command == "add":
            task = add_task(db_path, args.title, due=args.due, priority=args.priority)
            print(f"Added #{task['id']}: {task['title']}")
        elif args.command == "list":
            tasks = filter_tasks(
                load_tasks(db_path),
                status=args.status,
                due=args.due,
                due_before=args.due_before,
            )
            print(format_tasks(tasks))
        elif args.command == "done":
            task = update_task_status(db_path, args.id, "done")
            print(f"Completed #{task['id']}: {task['title']}")
        elif args.command == "status":
            task = update_task_status(db_path, args.id, args.value)
            print(f"Updated #{task['id']} -> {task['status']}")
        elif args.command == "delete":
            task = delete_task(db_path, args.id)
            print(f"Deleted #{task['id']}: {task['title']}")
    except (KeyError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0

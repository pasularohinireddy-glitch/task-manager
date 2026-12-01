# taskmgr — CLI Task Manager

A lightweight, installable command-line task manager built with Python's `argparse` subcommands and local JSON persistence.

## Features

- **`argparse` subcommands** (`add`, `list`, `done`, `status`, `delete`) — no interactive menu loop
- **Status & due-date filtering** (`--status`, `--due`, `--due-before`)
- **Zero runtime dependencies** (Python standard library only)
- **Installable CLI entry point** (`taskmgr` or `python -m taskmgr`)
- **Automated test suite** with `pytest`

## Installation

Clone the repository and install it in editable mode (or standard mode):

```bash
git clone https://github.com/pasularohinireddy-glitch/task-manager.git
cd task-manager
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage Examples

Add tasks with optional due dates and priorities:

```bash
taskmgr add "Finish capstone CLI" --due 2026-12-16 --priority high
taskmgr add "Write README" --due 2026-12-15
taskmgr add "Submit GitHub link"
```

List all tasks or filter by status / due date:

```bash
taskmgr list
taskmgr list --status todo
taskmgr list --status done
taskmgr list --due 2026-12-16
taskmgr list --due-before 2026-12-15
```

Update status or mark a task complete:

```bash
taskmgr status 2 in-progress
taskmgr done 1
```

Delete a task:

```bash
taskmgr delete 3
```

By default, tasks are stored in `~/.taskmgr/tasks.json`. You can override this with `--db path/to/tasks.json` or the `TASKMGR_DB` environment variable.

## Running Tests

```bash
pytest
```

## Design Decisions

- **JSON file storage**: Keeps persistence transparent, human-readable, and dependency-free instead of requiring an external database.
- **Explicit subcommands via `argparse`**: Matches standard CLI ergonomics (`git`, `gh`, `docker`) and makes scripting and testing straightforward.
- **`src/` layout + `pyproject.toml`**: Packages `taskmgr` as a real installable CLI tool with a `taskmgr` console script entry point.

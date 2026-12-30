"""Locate the Colive project root (tasks/, results/, and .env)."""

import os
from pathlib import Path


class LabRootError(RuntimeError):
    """Raised when no project root can be found."""


def _source_checkout() -> Path | None:
    candidate = Path(__file__).resolve().parents[1]
    if (candidate / "tasks").is_dir() and (candidate / "pyproject.toml").is_file():
        return candidate
    return None


def root() -> Path:
    """Returns COLIVE_ROOT, legacy LAB_ROOT, or this source checkout."""
    if value := os.environ.get("COLIVE_ROOT") or os.environ.get("LAB_ROOT"):
        return Path(value).expanduser().resolve()
    checkout = _source_checkout()
    if checkout is None:
        raise LabRootError(
            "No project root found. Set COLIVE_ROOT=/path/to/colive-b2b-outreacher (the directory containing tasks/)."
        )
    return checkout


def tasks_dir() -> Path:
    return root() / "tasks"


def results_dir() -> Path:
    return root() / "results"


def task_dir(task_name: str) -> Path:
    """Maps a task name such as `corporate-ma/draft-nda-markup` to its directory under `tasks/`."""
    parts = task_name.split("/")
    if len(parts) < 2:
        raise ValueError(
            f"Task name must have at least 2 parts (e.g., 'practice-area/task-slug'), got: {task_name}"
        )
    return tasks_dir() / Path(*parts)


def load_env() -> None:
    """Loads `KEY=value` lines from `<root>/.env` into `os.environ`, keeping variables that are already set.

    Does nothing when the file is absent.
    """
    env_path = root() / ".env"
    if not env_path.exists():
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                key, value = key.strip(), value.strip().strip('"').strip("'")
                if key and value:
                    os.environ.setdefault(key, value)

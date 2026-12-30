"""Colive use-case profiles for the shared research harness."""

import json
from pathlib import Path

from lab_core import paths

_PROFILE_PATH = Path(__file__).with_name("use_cases.json")


def load_profiles() -> dict:
    """Validate the registry before the UI or CLI offers any workflows."""
    data = json.loads(_PROFILE_PATH.read_text(encoding="utf-8"))
    profiles = data["use_cases"]
    if data["default"] not in profiles:
        raise ValueError("Unknown default Colive workflow")
    for name, profile in profiles.items():
        if task_owner(profile["default_task"]) != name:
            raise ValueError(f"Default task must belong to {name}")
        if not isinstance(profile.get("web_search_allowed", False), bool):
            raise ValueError(f"web_search_allowed must be a boolean for {name}")
        if name == "talent-acquisition" and profile.get("web_search_allowed"):
            raise ValueError("Talent Acquisition cannot enable public search")
    return data


def task_owner(task: str) -> str | None:
    """Derive the team from the task namespace, including for task-only runs."""
    parts = paths.relative_parts(task)
    if parts[0].casefold() != "colive":
        return None
    if parts[0] != "colive" or len(parts) < 3:
        raise ValueError(f"Invalid Colive task ID: {task!r}")
    return parts[1]


def resolve_workflow(
    use_case: str | None, task: str | None
) -> tuple[str | None, str, dict | None]:
    """Resolve a profile and task together before opening files or tools."""
    registry = load_profiles()
    if task is None:
        use_case = use_case or registry["default"]
    else:
        owner = task_owner(task)
        if use_case is not None and owner != use_case:
            raise ValueError(f"Task {task!r} does not belong to workflow {use_case!r}")
        if owner is None:
            return None, task, None
        use_case = owner
    if use_case not in registry["use_cases"]:
        raise ValueError(f"Unknown Colive workflow: {use_case!r}")
    profile = registry["use_cases"][use_case]
    return use_case, task or profile["default_task"], profile


def list_use_cases() -> list[str]:
    """Return supported use-case switch values."""
    return list(load_profiles()["use_cases"])


def get_use_case(name: str) -> dict:
    """Return one use-case profile or raise a useful error."""
    profiles = load_profiles()["use_cases"]
    try:
        return profiles[name]
    except KeyError as exc:
        supported = ", ".join(profiles)
        raise ValueError(f"Unknown Colive use case {name!r}. Choose one of: {supported}") from exc

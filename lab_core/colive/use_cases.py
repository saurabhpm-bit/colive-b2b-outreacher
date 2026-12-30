"""Colive use-case profiles for the shared research harness."""

import json
from pathlib import Path

_PROFILE_PATH = Path(__file__).with_name("use_cases.json")


def load_profiles() -> dict:
    """Return the checked-in Colive profiles."""
    return json.loads(_PROFILE_PATH.read_text(encoding="utf-8"))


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

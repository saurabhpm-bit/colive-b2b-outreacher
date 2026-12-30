"""Tests that packaging metadata and the documented install command agree."""

import re
import tomllib

from tests.conftest import BENCH_ROOT

_WHEEL_URL_RE = re.compile(
    r"releases/download/v(?P<tag>[0-9]+(?:\.[0-9]+)*)/lab_core-(?P<wheel>[0-9]+(?:\.[0-9]+)*)-py3-none-any\.whl"
)


def _pyproject_version() -> str:
    pyproject = tomllib.loads((BENCH_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return pyproject["project"]["version"]


def test_workbench_install_matches_lockfile():
    """Colive ships a source checkout plus the app extra."""
    lock = tomllib.loads((BENCH_ROOT / "uv.lock").read_text(encoding="utf-8"))
    (project,) = [p for p in lock["package"] if p["name"] == "lab-core"]
    assert project["version"] == _pyproject_version()
    assert {"name": "streamlit"} in project["optional-dependencies"]["app"]
    assert any(p["name"] == "streamlit" for p in lock["package"])
    readme = (BENCH_ROOT / "README.md").read_text(encoding="utf-8")
    assert "uv run --locked --extra app streamlit run app.py" in readme


def test_readme_install_command_matches_pyproject_version():
    """Any published wheel links must still match the project version."""
    version = _pyproject_version()
    readme = (BENCH_ROOT / "README.md").read_text(encoding="utf-8")

    found = _WHEEL_URL_RE.findall(readme)
    stale = [(tag, wheel) for tag, wheel in found if tag != version or wheel != version]
    assert not stale, (
        f"README install command points at {stale} but pyproject.toml is {version!r}. "
        "Update the README snippet in the same PR that bumps the version."
    )

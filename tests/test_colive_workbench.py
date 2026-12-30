"""Exercise the real Streamlit controls and private project staging without an API key."""

import itertools
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from lab_core.colive.use_cases import load_profiles
from tests.conftest import BENCH_ROOT

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

TEAMS = load_profiles()["use_cases"]


@pytest.fixture
def desk(tmp_path, monkeypatch):
    shutil.copy(BENCH_ROOT / "app.py", tmp_path)
    shutil.copytree(BENCH_ROOT / "tasks/colive", tmp_path / "tasks/colive")
    monkeypatch.setenv("COLIVE_ROOT", str(tmp_path))
    monkeypatch.setenv("COLIVE_MODEL", "default-model")
    monkeypatch.setenv("BRAVE_SEARCH_API_KEY", "fake-key")
    runs = []
    real_run = subprocess.run

    def fake_run(command, **kwargs):
        if command[1:3] != ["-m", "lab_core.harness.run"]:
            return real_run(command, **kwargs)
        team = command[command.index("--use-case") + 1]
        env = kwargs["env"]
        root = Path(env["COLIVE_ROOT"])
        task = root / "tasks" / TEAMS[team]["default_task"]
        config = json.loads((task / "task.json").read_text())
        packet = {f.name: f.read_bytes() for f in (task / "documents").iterdir()}
        runs.append((team, root, config["instructions"], packet, command, env.get("BRAVE_SEARCH_API_KEY")))
        run_id = command[command.index("--run-id") + 1]
        out = root / "results" / run_id / "output"
        out.mkdir(parents=True)
        for name in config["deliverables"]:
            (out / name).write_text(f"marker\nresult-{team}\n")
        (out.parent / "metrics.json").write_text(json.dumps({"source": team}))
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    app = AppTest.from_file(str(tmp_path / "app.py"), default_timeout=15).run()
    assert not app.exception
    return app, runs


def assert_reset(app, team):
    assert not app.exception
    assert app.selectbox[0].value == team
    assert app.multiselect[0].value == TEAMS[team]["cities"]
    assert app.text_area[0].value == ""
    assert app.text_input[0].value == "default-model"
    assert not app.file_uploader[0].value
    assert [c.value for c in app.checkbox] == ([True] if TEAMS[team]["web_search_allowed"] else [])
    assert "colive_last_run" not in app.session_state
    assert "colive_last_case" not in app.session_state
    assert not app.dataframe and not app.download_button and not app.json
    assert not app.success and not app.error
    assert not any("result-" in item.value for item in app.markdown)


@pytest.mark.parametrize("source,destination", itertools.permutations(TEAMS, 2))
def test_switch_and_return_clear_every_input_and_output(desk, source, destination):
    app, runs = desk
    app.selectbox[0].select(source).run()
    assert_reset(app, source)
    first_visit = app.session_state["visit"]
    app.text_area[0].input(f"brief-{source}")
    app.text_input[0].input(f"model-{source}")
    app.multiselect[0].set_value(TEAMS[source]["cities"][:1])
    app.file_uploader[0].upload("source.txt", source.encode(), "text/plain")
    if app.checkbox:
        app.checkbox[0].uncheck()
    app.run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert len(app.download_button) == 2
    assert app.dataframe[0].value.iloc[0, 0] == f"result-{source}"
    assert app.json
    team, first_root, instructions, files, command, search_key = runs[0]
    assert team == source and f"brief-{source}" in instructions
    assert files == {"01-source.txt": source.encode()}
    assert f"model-{source}" in command and "--no-web-search" in command
    assert search_key is None

    app.selectbox[0].select(destination).run()
    assert_reset(app, destination)
    assert all(first_visit not in key for key in app.session_state.keys())
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert len(runs) == 2
    team, second_root, instructions, files, command, search_key = runs[1]
    assert team == destination and second_root != first_root
    assert not files
    assert f"brief-{source}" not in instructions
    assert "Selected target cities: " + ", ".join(TEAMS[destination]["cities"]) in instructions
    assert "default-model" in command
    assert ("--web-search" in command) == TEAMS[destination]["web_search_allowed"]
    assert bool(search_key) == TEAMS[destination]["web_search_allowed"]
    assert app.dataframe[0].value.iloc[0, 0] == f"result-{destination}"
    assert len(app.download_button) == 2

    app.selectbox[0].select(source).run()
    assert_reset(app, source)
    assert app.session_state["visit"] != first_visit


def test_failed_retry_and_switch_discard_previous_result(desk, monkeypatch):
    app, runs = desk
    app.button[0].click().run()
    assert app.download_button
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess([], 1, "", "private-error"))
    app.button[0].click().run()
    assert app.error and app.code[0].value == "private-error"
    assert not app.download_button and not app.dataframe
    app.selectbox[0].select("talent-acquisition").run()
    assert_reset(app, "talent-acquisition")
    assert not app.code


def test_old_visit_finishing_after_switch_cannot_publish_results(desk, monkeypatch):
    app, runs = desk
    original_run = subprocess.run

    def finish_after_switch(*args, **kwargs):
        result = original_run(*args, **kwargs)
        app.session_state["visit"] = "another-visit"
        return result

    monkeypatch.setattr(subprocess, "run", finish_after_switch)
    app.button[0].click().run()
    assert len(runs) == 1
    assert_reset(app, app.selectbox[0].value)

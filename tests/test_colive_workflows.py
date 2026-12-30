"""Offline tests for team routing, file isolation and the agent loop."""

import itertools
import json
import shutil

import pytest

from lab_core.colive import use_cases
from lab_core.evaluation.run_eval import evaluate_run, evaluate_run_dual
from lab_core.harness import run
from lab_core.harness.adapters.base import ModelResponse, ToolCall
from tests.conftest import BENCH_ROOT

TEAMS = use_cases.load_profiles()["use_cases"]
TA = "talent-acquisition"
SAMPLE_ROWS = {
    "vas": {"company": "fictional-vas", "category": "Laundry", "contact_title": "Head of Partnerships"},
    TA: {"candidate_reference": "fictional-talent-acquisition", "target_role": "Community Manager"},
    "b2b-sales": {"company": "fictional-b2b-sales", "likely_buyer_function": "Employee relocation"},
    "graduate-living": {"institution": "fictional-graduate-living", "senior_sponsor_role": "Vice Chancellor"},
}


def cli(*flags):
    return run.parser.parse_args(["--model", "fixture", "--skills", *flags])


@pytest.fixture
def project(tmp_path, monkeypatch):
    shutil.copytree(BENCH_ROOT / "tasks/colive", tmp_path / "tasks/colive")
    monkeypatch.setenv("COLIVE_ROOT", str(tmp_path))
    monkeypatch.setenv("BRAVE_SEARCH_API_KEY", "fake-key")
    return tmp_path


@pytest.mark.parametrize("team", SAMPLE_ROWS)
@pytest.mark.parametrize("task_only", [False, True])
def test_run_uses_selected_packet_policy_and_outputs(
    project, team, task_only, make_scripted_adapter, monkeypatch
):
    """Use real file tools and a scripted model. No container or provider calls."""
    profile = TEAMS[team]
    task = profile["default_task"]
    for key, data in TEAMS.items():
        packet = project / "tasks" / data["default_task"] / "documents" / "packet.txt"
        packet.write_text(f"fictional-{key}")

    config = json.loads((project / "tasks" / task / "task.json").read_text())
    filenames = list(config["deliverables"])
    header = config["instructions"].split("Use stable CSV columns: ")[1].split(".")[0]
    fields = header.split(", ")
    record = SAMPLE_ROWS[team]
    assert record.keys() <= set(fields)
    csv = ",".join(fields) + "\n" + ",".join(record.get(field, "") for field in fields) + "\n"
    outputs = {name: csv if name.endswith(".csv") else f"fictional-{team}" for name in filenames}
    calls = [
        ToolCall("read", "read", json.dumps({"file_path": "packet.txt"})),
        *[ToolCall(name, "write", json.dumps({"file_path": name, "content": text}))
          for name, text in outputs.items()],
        ToolCall("done", "finish", json.dumps({"summary": team, "deliverables": filenames})),
    ]
    adapter = make_scripted_adapter([
        ModelResponse(message={"role": "assistant"}, tool_calls=[call]) for call in calls
    ])
    monkeypatch.setattr(run, "create_adapter", lambda **kwargs: adapter)
    monkeypatch.setattr(run.Sandbox, "start", lambda self: None)
    flags = ["--task", task] if task_only else ["--use-case", team]
    run.main(cli(*flags, "--run-id", "sample"))

    directory = project / "results/sample"
    saved = json.loads((directory / "config.json").read_text())
    assert (saved["use_case"], saved["task"]) == (team, task)
    expected_search = profile["web_search_allowed"] and not task_only
    assert saved["web_search_enabled"] is expected_search
    tools = adapter.chat.call_args.args[1]
    assert ("web_search" in {t["name"] for t in tools}) == expected_search
    assert "Colive research operating rules" in adapter.make_system_message.call_args.args[0]
    assignment = adapter.make_user_message.call_args.args[0]
    assert profile["contact_policy"] in assignment
    assert config["instructions"] in assignment
    assert all(TEAMS[k]["contact_policy"] not in assignment for k in TEAMS if k != team)
    assert {p.name: p.read_text() for p in (directory / "output").iterdir()} == outputs
    transcript = (directory / "transcript.jsonl").read_text()
    assert f"fictional-{team}" in transcript
    assert all(f"fictional-{k}" not in transcript for k in TEAMS if k != team)
    metrics = json.loads((directory / "metrics.json").read_text())
    assert metrics["finish_reason"] == "finish_tool"
    assert metrics["documents_read_list"] == ["packet.txt"]
    assert metrics["files_written"] == 2 and metrics["web_searches"] == 0


@pytest.mark.parametrize("profile,other", itertools.permutations(TEAMS, 2))
def test_mismatched_flags_rejected_before_staging(project, profile, other, capsys):
    with pytest.raises(SystemExit):
        run.main(cli("--use-case", profile, "--task", TEAMS[other]["default_task"]))
    assert "does not belong" in capsys.readouterr().err
    assert not (project / "results").exists()


def test_default_sibling_and_legacy_selection():
    assert use_cases.resolve_workflow(None, None)[0] == use_cases.load_profiles()["default"]
    sibling = "colive/vas/second-task"
    assert use_cases.resolve_workflow("vas", sibling) == ("vas", sibling, TEAMS["vas"])
    assert use_cases.resolve_workflow(None, "legacy/task") == (None, "legacy/task", None)
    with pytest.raises(ValueError):
        use_cases.resolve_workflow("vas", "legacy/task")


def test_candidate_search_cannot_be_forced(project, capsys):
    with pytest.raises(SystemExit):
        run.main(cli("--task", TEAMS[TA]["default_task"], "--web-search"))
    assert "unavailable" in capsys.readouterr().err
    assert not (project / "results").exists()


@pytest.mark.parametrize("change", [
    {"default_task": TEAMS["vas"]["default_task"]},
    {"web_search_allowed": "false"},
    {"web_search_allowed": True},
])
def test_invalid_candidate_profile_fails_closed(tmp_path, monkeypatch, change):
    registry = use_cases.load_profiles()
    registry["use_cases"][TA].update(change)
    path = tmp_path / "registry.json"
    path.write_text(json.dumps(registry))
    monkeypatch.setattr(use_cases, "_PROFILE_PATH", path)
    with pytest.raises(ValueError):
        use_cases.load_profiles()


@pytest.mark.parametrize("task", [
    "colive/vas/../talent-acquisition/candidate-sourcing",
    "colive/vas//test", "colive/vas/./test", "Colive/vas/test", "colive/unknown/task",
    r"colive\vas\test", "colive/vas", "/colive/vas/test", "legacy/../colive/vas/task",
])
def test_aliases_and_unregistered_teams_rejected(task):
    with pytest.raises(ValueError):
        use_cases.resolve_workflow(None, task)


def test_other_teams_document_root_rejected(project):
    task = TEAMS["vas"]["default_task"]
    path = project / "tasks" / task / "task.json"
    data = json.loads(path.read_text())
    data["docs_dir"] = str(project / "tasks" / TEAMS[TA]["default_task"] / "documents")
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="documents must belong"):
        run.main(cli("--use-case", "vas"))


@pytest.mark.parametrize("subpath", ["output/new", "workspace/new", "another"])
def test_cannot_nest_inside_a_run(project, capsys, subpath):
    directory = project / "results/previous"
    directory.mkdir(parents=True)
    (directory / "config.json").write_text(json.dumps({"task": TEAMS[TA]["default_task"]}))
    with pytest.raises(SystemExit):
        run.main(cli("--use-case", "vas", "--run-id", f"previous/{subpath}"))
    assert "cannot be nested" in capsys.readouterr().err
    assert not (directory / subpath).exists()


def test_existing_run_cannot_be_remounted_or_graded_by_another_team(project, capsys, make_mock_judge):
    directory = project / "results/shared"
    directory.mkdir(parents=True)
    (directory / "config.json").write_text(json.dumps({"task": TEAMS[TA]["default_task"], "use_case": TA}))
    old = directory / "scores_dual.json"
    old.write_text("previous-result")
    with pytest.raises(SystemExit):
        run.main(cli("--use-case", "vas", "--run-id", "shared"))
    assert "already exists" in capsys.readouterr().err
    with pytest.raises(ValueError, match="does not match"):
        evaluate_run("shared", TEAMS["vas"]["default_task"], judge=make_mock_judge())
    with pytest.raises(ValueError, match="does not match"):
        evaluate_run_dual("shared", TEAMS["vas"]["default_task"])
    assert old.read_text() == "previous-result"

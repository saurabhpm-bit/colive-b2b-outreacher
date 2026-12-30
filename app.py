"""Local Colive research workbench.

Run with: uv run --locked --extra app streamlit run app.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st

from lab_core import paths
from lab_core.colive.use_cases import load_profiles

PROJECT_ROOT = Path(__file__).resolve().parent
ALLOWED_UPLOAD_TYPES = ["csv", "docx", "pdf", "pptx", "txt", "xlsx"]
MAX_UPLOAD_BYTES = 20 * 1024 * 1024

paths.load_env()

st.set_page_config(
    page_title="Colive Research Desk",
    page_icon="🏠",
    layout="wide",
)

st.markdown(
    """
    <style>
      :root {
        --plum: #2B001F;
        --cream: #FFF5CA;
        --navy: #0F172A;
        --ink: #1E293C;
        --line: #E2E6EC;
        --paper: #FFFFFF;
      }
      .stApp { background: #F7F8FA; color: var(--navy); }
      [data-testid="stSidebar"] { background: var(--paper); border-right: 1px solid var(--line); }
      h1, h2, h3 { color: var(--plum); letter-spacing: -0.025em; }
      .hero {
        background: var(--plum);
        color: var(--cream);
        padding: 1.45rem 1.65rem;
        border-radius: 14px;
        margin: .25rem 0 1.25rem;
      }
      .hero h1 { color: var(--cream); font-size: 2rem; margin: 0 0 .3rem; }
      .hero p { color: #FFF5CA; margin: 0; opacity: .92; }
      .section-title { color: var(--plum); font-size: 1.1rem; font-weight: 700; margin: .3rem 0 .7rem; }
      div[data-testid="stMetric"] {
        background: var(--paper); border: 1px solid var(--line);
        padding: .85rem 1rem; border-radius: 10px;
      }
      .stButton > button[kind="primary"] {
        background: var(--plum); color: var(--cream); border: 1px solid var(--plum);
        border-radius: 8px; font-weight: 650;
      }
      .stButton > button[kind="primary"]:hover { background: #4B123C; border-color: #4B123C; }
      button:focus-visible, input:focus-visible, textarea:focus-visible {
        outline: 3px solid #70A0FF !important; outline-offset: 2px !important;
      }
      .note {
        background: var(--cream); border-left: 4px solid var(--plum);
        padding: .8rem 1rem; border-radius: 4px; color: var(--ink);
      }
      @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; } }
    </style>
    """,
    unsafe_allow_html=True,
)

profile_data = load_profiles()
profiles = profile_data["use_cases"]
case_ids = list(profiles)
default_case = profile_data.get("default", "b2b-sales")
default_index = case_ids.index(default_case) if default_case in case_ids else 0

st.markdown(
    """
    <div class="hero">
      <h1>Colive Research Desk</h1>
      <p>Switching teams clears the current inputs and results. Saved runs stay on this device.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1.05, 1], gap="large")
with left:
    st.markdown('<div class="section-title">Choose a team workflow</div>', unsafe_allow_html=True)
    selected_case = st.selectbox(
        "Use case",
        case_ids,
        index=default_index,
        format_func=lambda key: profiles[key]["label"],
        label_visibility="collapsed",
        key="colive_team",
    )
    # Every visit gets fresh widget IDs, even A → B → A. Late upload events
    # and button clicks from a previous visit must not affect the next one.
    if st.session_state.get("active_team") != selected_case:
        st.session_state["active_team"] = selected_case
        st.session_state["visit"] = uuid.uuid4().hex
        st.session_state.pop("colive_last_run", None)
    visit = st.session_state["visit"]
    profile = profiles[selected_case]
    st.write(profile["purpose"])
    cities = st.multiselect(
        "Target cities",
        profile.get("cities", []),
        default=profile.get("cities", []),
        help="Choose the cities relevant to this run.",
        key=f"cities-{visit}",
    )
    extra_brief = st.text_area(
        "What should the agent focus on?",
        placeholder="Describe the scope, evidence to look for and exclusions.",
        height=115,
        key=f"brief-{visit}",
    )

with right:
    st.markdown('<div class="section-title">Run settings</div>', unsafe_allow_html=True)
    model = st.text_input(
        "Model",
        value=os.environ.get("COLIVE_MODEL", "openai/gpt-5"),
        help="Use a model ID supported by the harness and configure its provider key in .env.",
        key=f"model-{visit}",
    )
    web_search = False
    if profile.get("web_search_allowed"):
        search_key_ready = bool(os.environ.get("BRAVE_SEARCH_API_KEY"))
        web_search = st.checkbox(
            "Use public web search",
            value=search_key_ready,
            disabled=not search_key_ready,
            help="Search is enabled only when BRAVE_SEARCH_API_KEY is configured.",
            key=f"search-{visit}",
        )
        if not search_key_ready:
            st.caption("Add BRAVE_SEARCH_API_KEY to .env to enable public discovery.")
    else:
        st.info("This workflow uses approved files only. Public web search is disabled.")

    uploaded_files = st.file_uploader(
        "Add approved source files",
        type=ALLOWED_UPLOAD_TYPES,
        accept_multiple_files=True,
        help="Accepted: CSV, Excel, Word, PDF, PowerPoint, and text. Maximum 20 MB per file.",
        key=f"uploads-{visit}",
    )
    if selected_case == "talent-acquisition" and not uploaded_files:
        st.caption("Add an authorized role brief and candidate packet. Without them, the run can prepare an intake checklist.")

st.markdown(
    '<div class="note">Files stay in this local project’s ignored results folder. The selected model provider receives the uploaded content for processing. Upload only records your team is authorized to use.</div>',
    unsafe_allow_html=True,
)
st.write("")

def launch_workflow(
    use_case: str,
    target_cities: list[str],
    brief: str,
    model_id: str,
    uploads,
    use_search: bool,
) -> dict:
    """Prepare a private run copy, execute the existing harness, and return its artifacts."""
    run_key = f"ui-{use_case}-{uuid.uuid4().hex[:10]}"
    work_root = PROJECT_ROOT / "results" / "workbench" / run_key
    project_root = work_root / "project"
    selected = profiles[use_case]
    if use_search and not selected.get("web_search_allowed"):
        raise ValueError("Public search is disabled for this workflow.")
    task_name = selected["default_task"]
    # Stage the assignment and the current uploads only. In particular, don't
    # copy packets that a CLI user may have left in the checkout.
    source = paths.scoped_path(PROJECT_ROOT / "tasks", f"{task_name}/task.json")
    task_config = json.loads(source.read_text(encoding="utf-8"))
    if not task_config.get("instructions"):
        raise ValueError("Workbench tasks require inline instructions.")
    if task_config.get("docs_dir", "documents") != "documents":
        raise ValueError("Workbench inputs must use the task's documents directory.")
    work_root.mkdir(parents=True, exist_ok=False)
    target_task = project_root / "tasks" / task_name
    target_task.mkdir(parents=True)

    task_json_path = target_task / "task.json"
    run_context = []
    if target_cities:
        run_context.append("Selected target cities: " + ", ".join(target_cities) + ".")
    if brief.strip():
        run_context.append("Additional team brief: " + brief.strip())
    if run_context:
        task_config["instructions"] += "\n\n" + "\n".join(run_context)
    task_json_path.write_text(json.dumps(task_config, indent=2) + "\n", encoding="utf-8")

    documents_dir = target_task / "documents"
    documents_dir.mkdir()
    for index, upload in enumerate(uploads or [], start=1):
        if upload.size > MAX_UPLOAD_BYTES:
            raise ValueError(f"{upload.name} exceeds the 20 MB upload limit.")
        safe_name = "".join(char for char in upload.name if char.isalnum() or char in "._-")
        if not safe_name:
            safe_name = f"input-{index}"
        (documents_dir / f"{index:02d}-{safe_name}").write_bytes(upload.getvalue())

    command = [
        sys.executable,
        "-m",
        "lab_core.harness.run",
        "--model",
        model_id.strip(),
        "--use-case",
        use_case,
        "--run-id",
        run_key,
        "--no-web-search" if not use_search else "--web-search",
    ]
    env = os.environ.copy()
    env["COLIVE_ROOT"] = str(project_root)
    if not use_search:
        env.pop("BRAVE_SEARCH_API_KEY", None)
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=3600,
        check=False,
    )
    output_dir = project_root / "results" / run_key / "output"
    return {
        "use_case": use_case,
        "run_key": run_key,
        "work_root": work_root,
        "output_dir": output_dir,
        "returncode": completed.returncode,
        "details": (completed.stderr or completed.stdout)[-12000:] if completed.returncode else "",
    }


run_col, status_col = st.columns([1, 2])
with run_col:
    start_run = st.button("Run research", type="primary", width="stretch", key=f"run-{visit}")
with status_col:
    st.caption("The run uses the selected profile, approved files, and the shared Colive agent harness.")

if start_run:
    st.session_state.pop("colive_last_run", None)
    if not model.strip():
        st.error("Enter a model ID before starting.")
    else:
        try:
            with st.spinner("Research is running. This can take a few minutes."):
                result = launch_workflow(
                    selected_case,
                    cities,
                    extra_brief,
                    model,
                    uploaded_files,
                    web_search,
                )
            if st.session_state["visit"] != visit:
                st.stop()
            st.session_state["colive_last_run"] = (visit, result)
            if result["returncode"] == 0:
                st.success(f"Run complete: {result['run_key']}")
            else:
                st.error("The run stopped with an error. Review the details below.")
        except subprocess.TimeoutExpired:
            st.error("The run exceeded the 60-minute limit. Shorten the task or reduce the input packet.")
        except Exception as exc:
            st.error(f"Could not start the run: {type(exc).__name__}: {exc}")

result_visit, last_run = st.session_state.get("colive_last_run", (None, None))
if last_run and result_visit == visit and last_run["use_case"] == selected_case:
    st.divider()
    st.subheader("Run results")
    st.caption(f"Use case: {profile['label']} · Run: {last_run['run_key']}")
    if last_run["returncode"] != 0:
        details = last_run["details"]
        if details:
            with st.expander("Runner details"):
                st.code(details[-12000:])
    output_dir = Path(last_run["output_dir"])
    output_files = sorted(path for path in output_dir.glob("*") if not path.is_symlink() and path.is_file())
    if not output_files:
        st.info("No deliverable files were created for this run yet.")
    for output_file in output_files:
        with st.expander(output_file.name, expanded=output_file.suffix.lower() == ".csv"):
            if output_file.suffix.lower() == ".csv":
                try:
                    st.dataframe(pd.read_csv(output_file), width="stretch", hide_index=True)
                except Exception as exc:
                    st.caption(f"Could not preview this CSV: {exc}")
            elif output_file.suffix.lower() in {".md", ".txt"}:
                st.markdown(output_file.read_text(encoding="utf-8", errors="replace"))
            st.download_button(
                f"Download {output_file.name}",
                data=output_file.read_bytes(),
                file_name=output_file.name,
                key=f"download-{last_run['run_key']}-{output_file.name}",
                width="stretch",
            )

    transcript = Path(last_run["work_root"]) / "project" / "results" / last_run["run_key"] / "transcript.jsonl"
    metrics = Path(last_run["work_root"]) / "project" / "results" / last_run["run_key"] / "metrics.json"
    with st.expander("Run details"):
        if metrics.exists():
            st.json(json.loads(metrics.read_text(encoding="utf-8")))
        st.caption("Run artifacts are saved under results/workbench/.")
        if transcript.exists():
            st.caption(f"Transcript saved: {transcript.name}")

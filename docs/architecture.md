# Architecture and execution flow

[Developer guide](../DEVELOPMENT.md) · [Configuration](configuration.md) · [Output contracts](data-contracts.md)

The workbench and CLI share a Python runner. Files on disk carry the assignment and results between stages. Each run has a working directory, a read-only document mount and a writable output directory.

```mermaid
flowchart TD
    UI["Streamlit workbench"] --> Copy["Copy task, brief and uploads"]
    Copy --> Runner["Run selected profile and task"]
    CLI["Command line"] --> Runner
    Registry["Profile registry and task.json"] --> Runner
    Runner --> Loop["Agent loop and model adapter"]
    Loop <--> Model["Configured model provider"]
    Loop <--> Tools["Tool executor"]
    Tools <--> Podman["Podman document and shell tools"]
    Tools <--> Search["Optional Brave search on host"]
    Podman --> Files["CSV and Markdown output"]
    Files --> Review["Team review"]
    Files --> Eval["Optional evaluation and reports"]
```

## Follow one run

1. **Select a profile.** [use_cases.py](../lab_core/colive/use_cases.py) reads [use_cases.json](../lab_core/colive/use_cases.json) beside the module. The UI builds a select box, while the CLI builds `--use-case` choices. The workbench uses the selected profile’s default task.
2. **Prepare a task.** [launch_workflow](../app.py) reads only the selected `task.json`, creates an empty `documents/` directory, appends the cities and brief to the copied instructions, saves numbered uploads and sets `COLIVE_ROOT` for the child process. The standalone CLI reads the task in place. [paths.py](../lab_core/paths.py) resolves roots and environment files.
3. **Assemble model messages.** [run.py](../lab_core/harness/run.py) validates the task, resolves tools and opens the sandbox. Its system message includes the [workspace prompt](../lab_core/harness/system_prompt.md), optional finish guidance, [Colive rules](../lab_core/harness/colive_system_prompt.md) for a selected profile, optional search guidance and enabled document manuals. The first user message includes the profile label, `system_context`, `contact_policy` and task instructions. Rubrics and the deliverables map are separate from this assignment.
4. **Execute.** [agent_loop.py](../lab_core/harness/agent_loop.py) calls the [model adapter](../lab_core/harness/adapters/base.py), passes tool calls to [ToolExecutor](../lab_core/harness/tools.py), logs the turn and feeds tool results back to the model. The standard document skills cover Word, PowerPoint and Excel. The four Colive tasks request CSV and Markdown.
5. **Finish.** The runner stops the sandbox after the loop and normally writes metrics. The explicit `finish` tool checks files the agent claims to have produced, with up to two retries for missing files. A text response without tool calls can also end the run. Neither path guarantees that every expected file or column exists.
6. **Review or grade.** The workbench previews top-level CSV, Markdown and text files and offers downloads. A separate [evaluation command](eval-strategies.md) reads matching files and uses the task’s rubric.

## Where data goes

| Operation | Execution location | Boundary |
| --- | --- | --- |
| `bash`, `read`, `write`, `edit`, `glob`, `grep` | [Podman sandbox](../lab_core/sandbox/README.md) | Network disabled by default. `/workspace/documents` is read only. Scratch space and `/workspace/output` are writable. |
| Model request | Host adapter | Prompt, model history and requested document excerpts can go to the configured provider. |
| `web_search` | Host executor | A model-generated query can go to Brave for an eligible profile. The sandbox stays isolated. |
| Grading | Host evaluator and judge adapters | The evaluator converts output files to text and sends relevant material to each selected judge. |

## Where to find a run

For the CLI, the run directory is `<root>/results/<run-id>/`. The default identifier follows `<task>/<short-model>[-effort]/<timestamp>`. An explicit `--run-id` replaces that whole identifier.

For the workbench, `<key>` looks like `ui-vas-0123456789`. The copied project is `results/workbench/<key>/project/` in the checkout. Its task and uploads are under `tasks/<task-id>/`. Its run is under `results/<key>/` inside that same project.

| File or directory in the run | Use |
| --- | --- |
| `config.json` | Check the chosen model, profile, task, search flag, limits, image and start time. It omits the full effective assignment. |
| `transcript.jsonl` | Inspect assistant turns, tool arguments and results. It can contain source records. |
| `workspace/` | Find scratch files and copied skill scripts. |
| `output/` | Review deliverables. |
| `metrics.json` | Check termination, turns, tokens, elapsed time, document and tool counters. An interrupted run may lack it. |
| `scores*.json` and `report.html` | Inspect optional grading. |

Each team change starts a new visit with fresh controls. Streamlit drops the previous result and displays a completed run only for the matching visit and team. Switching back also starts fresh. The CLI reserves a new run directory before mounting output or workspace files. Old run folders remain on disk under the [data handling policy](../SECURITY.md).

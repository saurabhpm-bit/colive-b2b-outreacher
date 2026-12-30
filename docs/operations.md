# Local operations and troubleshooting

[First run](tutorial.md) · [Configuration](configuration.md) · [Data handling](../SECURITY.md)

## Locate an earlier run

For the CLI, start with the path printed under `Results saved to`. For the workbench, copy the ID shown beside the last result and open `results/workbench/<key>/project/results/<key>/` from the checkout. If the session has closed, look under `results/workbench/` for the corresponding team and modification time.

1. Read `config.json` for the actual profile, task, model and search setting. For UI runs inspect the copied `project/tasks/<task-id>/task.json` for the brief and selected cities.
2. Check `metrics.json` for `finish_reason`, `turn_count` and `web_searches`. Inspect `output/` even if the process exited successfully.
3. If necessary, inspect `transcript.jsonl` locally for the last tool call and error. It can contain complete source passages and contact data. Keep it out of public support messages.

## Dependency resolution

At [the initial workbench revision](https://github.com/saurabhpm-bit/colive-b2b-outreacher/tree/60d8e0c1162216328a69a8e491bc033655c40d0a), [pyproject.toml](../pyproject.toml) declares `lab-core` 1.6.0 and the `app` extra. [uv.lock](../uv.lock) records 1.5.0 and lacks Streamlit. The CI workflows use `uv sync --locked`, so they can stop before checking the code.

For local development, `uv sync --extra app` resolves the application environment and may rewrite the lockfile. If maintaining the dependency set, regenerate and review the lockfile against the project metadata before committing it in a dependency change.

```bash
uv lock
git diff -- pyproject.toml uv.lock
uv sync --locked --extra app
```

The bootstrap requests all extras. If an optional provider fails to resolve, inspect the dependency error before changing package versions. For the workbench alone the `app` extra supplies Streamlit. You still need a working Podman runtime and sandbox image to execute an agent.

## Diagnose by symptom

| Symptom | What to inspect or do |
| --- | --- |
| Bootstrap ends with a legal task example | The setup script retains an upstream example. Launch the [Colive workbench](tutorial.md) or select `--use-case`. |
| Streamlit missing | Run `uv run --extra app streamlit run app.py --server.address 127.0.0.1` from the repository root. |
| Container cannot start | Check `podman info`. On macOS or Windows check `podman machine list` and start a stopped VM with `podman machine start`. Check that the host can mount the project path. |
| Image pull fails | The default image can build locally. Inspect the build output and [sandbox requirements](../lab_core/sandbox/README.md). |
| Provider authentication fails | Match the model prefix to the credential. Check the selected root and any pre-existing process variables without printing keys. Restart Streamlit after editing `.env`. |
| A new profile is missing | Check the registry loaded by the imported package, its JSON syntax and the spelling of the ID. Restart the process. |
| Task or documents not found | Match `default_task` to the path under `<root>/tasks/`. Include a `documents/README.md` so Git preserves the folder. Avoid shared directories outside the copied UI task. |
| Search is unavailable | Check the selected profile, key, CLI options and `web_search_enabled`. TA disables it. No tool calls can also mean the model chose the packet alone. |
| No leads or contacts | Inspect the evidence, dates and tool results. A starter README contains no prospect records. Add supported material or use eligible public discovery. Leave unsupported fields empty. |
| City selection seems ignored | The UI appends a city request to existing instructions. State the exclusion explicitly in the brief and review the rows. Empty selection adds no city restriction. |
| Wrong file, missing sheet or old results | Check the run key, top-level `output/` files and exact names from the [contract](data-contracts.md). A new team selection can still show the prior run. Use a new ID for each retry. |
| Evaluation cannot find a run | Use the path relative to `results/`, without `output/`. Match the root and task ID as shown in [evaluation](eval-strategies.md). |
| Judge reports an unknown provider | Pass a supported bare judge ID such as `gpt-5`. A prefixed agent ID is handled differently. |
| No dual score appears | Check the individual judge files for grading errors. Repair unreadable output or provider access before regrading. |

## Incomplete or long runs

`finish_tool` and `no_tool_calls` count as clean termination. Verify both outputs separately. For `max_turns_exceeded`, inspect repeated calls and narrow the assignment before increasing the limit. For `context_overflow`, reduce the packet or set a positive `--max-result-chars` on the CLI. The UI process times out after 60 minutes. A forced interruption may leave partial files, no metrics or a running sandbox.

Use `podman ps` to identify a container left by an interrupted run. Confirm it belongs to that run using its mounts and creation time before stopping it. Preserve needed evidence privately. Start a fresh run with a new ID. There is no workbench resume control.

For a support request, include OS, commit, profile ID, task ID, model ID, search setting, failure stage and a sanitised error. Use the [security guidance](../SECURITY.md) if any credentials or personal records were exposed.

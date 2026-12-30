# First run on a developer machine

[Developer guide](../DEVELOPMENT.md) · [Configuration](configuration.md) · [Troubleshooting](operations.md)

This walkthrough uses a fictional employer. It needs a model provider key and makes no public searches. The model provider may charge for the run. You can inspect task definitions without a provider key.

## Set up the checkout

Use a source checkout because the workbench and task folders live outside the installed Python package. If you already have the repository, start in its root directory.

```bash
git clone https://github.com/saurabhpm-bit/colive-b2b-outreacher.git
cd colive-b2b-outreacher
```

The [setup script](../scripts/setup.sh) installs missing prerequisites where supported, runs `uv sync --all-extras`, prepares Podman and pulls or builds the sandbox image. It can install system packages. Python must be 3.12 or 3.13. Use Pandoc 3.5 or later for Word grading.

- On macOS, have Homebrew available. The script initialises or starts the Podman machine if needed.
- On Linux, Podman must work for the account running the workbench.
- On Windows, the script targets Git Bash, Windows 11, virtualisation and WSL2. If it requests a reboot after setting up WSL2, rerun it afterwards.

```bash
bash scripts/setup.sh
cp -n .env.example .env
```

At the Colive 1.6.0 metadata change, [uv.lock](../uv.lock) still listed `lab-core` 1.5.0 without Streamlit. Normal sync may update it locally. See [dependency resolution](operations.md#dependency-resolution) before relying on locked installs. The legal example printed by the bootstrap is inherited. Use the Colive commands below.

Open `.env` in your editor. For the example, set `OPENAI_API_KEY` to your own local credential and leave `COLIVE_MODEL=openai/gpt-5` if your account supports that model. You can instead choose a supported model and its matching key. The [configuration guide](configuration.md) explains the difference between the workbench and CLI.

To inspect the installed tasks and start the local interface, run

```bash
uv run python -m lab_core.utils.list_tasks --area colive
uv run python -m lab_core.utils.describe_task colive/b2b-sales/employer-account-research
uv run --extra app streamlit run app.py --server.address 127.0.0.1
```

## Run the example in the workbench

1. Open the local address printed by Streamlit. Select **B2B employer housing sales**, keep only **Bengaluru** and turn off **Use public web search**. If the switch is unavailable, search is already off.
2. Save the block below as `employer-packet.txt` outside the checkout. Upload it under **Add approved source files**.

```text
Fictional training packet. All names and events below are invented.
Record A, 10 January 2027. Sample Employer A plans to transfer 60 staff
to Whitefield, Bengaluru, in April. Administration will coordinate
joining logistics. Housing demand, duration and budget are unknown.
The only published route in this fictional packet is the general
administration form at https://employer-a.example/admin.
Record B, 11 January 2027. Sample Employer B opened a sales office
in Jaipur. The packet contains no evidence of a Bengaluru project.
```

3. Paste the following brief into **What should the agent focus on?**

> Work only from the attached fictional packet. Limit results to Bengaluru. Put eligible accounts in employer-leads.csv using the task’s exact columns. In employer-account-brief.md, explain any exclusion, cite the record ID and ask one question about unconfirmed demand. Label the exercise fictional. Leave unavailable contact fields blank.

4. Choose **Run research**. The workbench waits for completion. Expand the CSV and brief, then download both files if needed.

### Review the result

A useful output includes Employer A, identifies Administration and separates the 60 transfers from any estimate of beds. A suitable question is “How many transferees will need temporary accommodation in Whitefield, and for how long?” Record B belongs in the exclusion note. Neither record supports a named contact, phone number or direct email.

The `.example` address is fictional. The exercise illustrates evidence handling. It does not establish actual demand or verify the contact route. Check filenames and headers against the [B2B Sales contract](data-contracts.md#b2b-sales).

## Run the same example from the CLI

For an isolated CLI run, work from the checkout and use a new private directory for the task copy. In this example use the same terminal throughout. Start with the model provider key available in your shell, or fill in the local template created below. `COLIVE_ROOT` changes where the runner looks for `.env`.

```bash
mkdir -p results
demo_root="$(mktemp -d "$PWD/results/colive-demo.XXXXXXXX")"
task_id="colive/b2b-sales/employer-account-research"
mkdir -p "$demo_root/tasks/$task_id"
cp -R "tasks/$task_id/." "$demo_root/tasks/$task_id/"
cp .env.example "$demo_root/.env"
printf '%s\n' "$demo_root"
```

Save the example packet in the printed directory under `tasks/colive/b2b-sales/employer-account-research/documents/employer-packet.txt`. To add the example brief without editing the live task, run the following in the same shell. The Python snippet updates only the private task copy. The final command starts a document-only run.

```bash
uv run python - "$demo_root/tasks/$task_id/task.json" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
task = json.loads(path.read_text(encoding="utf-8"))
task["instructions"] += (
    "\n\nSelected target cities: Bengaluru.\n"
    "Work only from the attached fictional packet. Limit results to Bengaluru. "
    "Put eligible accounts in employer-leads.csv using the task’s exact columns. "
    "In employer-account-brief.md, explain any exclusion, cite the record ID "
    "and ask one question about unconfirmed demand. Label the exercise fictional. "
    "Leave unavailable contact fields blank."
)
path.write_text(json.dumps(task, indent=2) + "\n", encoding="utf-8")
PY

COLIVE_ROOT="$demo_root" uv run python -m lab_core.harness.run \
  --model openai/gpt-5 --use-case b2b-sales --no-web-search \
  --run-id employer-demo-01
```

Inspect `$demo_root/results/employer-demo-01/output/`. Use a new run ID each time. [Evaluation](eval-strategies.md) explains how to grade this run before removing the temporary directory. Remove the demo copy and any credentials in it when finished.

For the inherited benchmark walkthrough, see the [earlier tutorial](https://github.com/saurabhpm-bit/colive-b2b-outreacher/blob/60d8e0c1162216328a69a8e491bc033655c40d0a/docs/tutorial.md).

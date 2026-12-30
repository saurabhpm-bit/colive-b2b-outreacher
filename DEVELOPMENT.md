# Developing Colive Research Desk

Colive Research Desk adapts Harvey AI’s open-source Legal Agent Benchmark (LAB) for lead research and recruiter review. Developers work on the `lab_core` Python package in this repository. Running the application requires a configured model provider. There is no dependency on a Harvey account or hosted Harvey service.

## Start here

1. Follow [local setup and first run](docs/tutorial.md). Run the fictional employer example to see the CSV, brief and run directory together.
2. Read [how the teams use the product](docs/colive-use-cases.md). Pick the decision a colleague needs to make after reading the output.
3. Trace [one run through the architecture](docs/architecture.md) and locate the smallest change in the table below.
4. Review the [output contract](docs/data-contracts.md) and [evaluation guide](docs/eval-strategies.md) before changing a prompt or rubric. Follow [contribution guidance](CONTRIBUTING.md) when handing off the change.

## Where to make a change

| Desired change | Start here | What else to consider |
| --- | --- | --- |
| Focus one run on a locality, industry or intake | City selector and brief in [app.py](app.py) | Check that the resulting rows stay in scope. The selector adds text to the assignment. |
| Change a team’s default workflow or policy | [Profile registry](lab_core/colive/use_cases.json) and [field reference](docs/configuration.md) | Update the matching task if its inline instructions still name old cities or roles. |
| Give an existing team another deliverable | Add a sibling task under [tasks/colive](tasks/colive) | Use the CLI with both selectors. The workbench exposes one default task per profile. |
| Add a new team | [Worked fifth use case](docs/adding-a-use-case.md) | Add a registry entry and task folder. Check visible copy and any special input or tool restrictions. |
| Change CSV fields, grading or filenames | The relevant `task.json` | Update inline instructions, deliverables, criterion references, [column reference](docs/data-contracts.md) and the team guide together. |
| Change every Colive run | [Colive operating rules](lab_core/harness/colive_system_prompt.md) | Check all teams, especially TA. The [base prompt](lab_core/harness/system_prompt.md) also affects inherited benchmark tasks. |
| Change model access or tools | [Runner](lab_core/harness/run.py), [adapters](lab_core/harness/adapters) and [tool executor](lab_core/harness/tools.py) | Enforce availability in execution as well as in the model’s tool list. See [integration design](docs/integrations.md). |
| Change scoring or reports | [Evaluator](lab_core/evaluation/run_eval.py), [scoring](lab_core/evaluation/scoring.py) and [report](lab_core/evaluation/report.py) | Keep the evaluation model and task version in any comparison. |

## What the application does today

The Streamlit workbench starts a local subprocess for one selected workflow. The CLI can also run a named task. Both reuse the same agent loop, document tools, isolated Podman workspace and model adapters. Optional public search returns snippets and URLs for eligible workflows. The model writes proposed deliverables. A reviewer checks the files and evidence before acting.

A useful example is an employer announcing 60 transfers. The announcement supports a transfer count. Only the employer can confirm how many people need accommodation, for how long and who pays. A useful lead preserves that distinction and gives the sales team a question to ask.

The runner checks that every Colive task belongs to the selected team. Each workbench visit starts with new controls and stages only that visit’s uploads. Verify these guarantees using the [runner tests](tests/test_colive_workflows.py) and [switch tests](tests/test_colive_workbench.py). See [repository checks](CONTRIBUTING.md#repository-checks) for the commands.

## Decisions for the next iteration

| Priority | Change to consider | Completion criterion |
| --- | --- | --- |
| 1 | Make the output contract executable | A run reports missing files, incorrect headers and unsupported contact data before a sheet is marked ready for review. |
| 2 | Make research reproducible | Store a safe snapshot of the resolved brief, prompt and task versions and input references with the run. Replaying a run identifies the same evidence. |
| 3 | Add a reviewed handoff to the CRM | The reviewer can preview matches, exclusions and changes. Repeating an approved handoff cannot create a duplicate. TA records remain outside sales exports. |

These are proposed improvements. [Integration design](docs/integrations.md) separates available capabilities from planned work. [Security and data handling](SECURITY.md) and [operations](docs/operations.md) cover local storage, external processing, interrupted runs and common failures.

## Source of truth

When documents disagree with code, check the [profile loader](lab_core/colive/use_cases.py), [runner](lab_core/harness/run.py), selected `task.json` and [workbench](app.py) together. The [change history](CHANGELOG.md) gives context for inherited behaviour. Keep the [MIT notice](LICENSE) with distributions.

# Reviewing and grading Colive research

[Developer guide](../DEVELOPMENT.md) · [Output contracts](data-contracts.md) · [First run](tutorial.md)

Use the CSV and brief to decide whether a team can act on the research. Use the optional evaluator to compare how consistently different models or prompts meet the written criteria. The evaluator reads submitted outputs. It does not visit the cited pages or independently confirm a person’s role.

## Review the evidence first

| Workflow | Example of a supportable statement | Point to question |
| --- | --- | --- |
| VAS | A published offer describes a corporate wellness programme. | Does it apply to residents in the selected locality? |
| TA | The supplied record describes two years of shift supervision. | Does it document the escalation responsibility in the job brief? |
| B2B Sales | The employer announced transfers to Bengaluru. | How many people require housing, when and for how long? |
| Graduate Living | A residence policy limits places for a specific intake. | Has the institution documented overflow or requested an external partner? |

Compare the expected filenames and header with [the contract](data-contracts.md). Open cited sources before treating contact routes as verified. Keep a missing source, unsupported personal detail or fabricated claim out of a handoff even if the rubric passes.

## Grade an existing run

Grading is a separate operation. It can send deliverables to additional providers and incur charges. Choose judges authorised for the data. The CLI takes the exact task ID and a **run ID relative to the selected root’s results folder**. Read both from the run’s `config.json`. Judge IDs use bare model names. The agent’s `openai/` prefix does not belong in `--judges`.

For the [CLI tutorial](tutorial.md#run-the-same-example-from-the-cli), use the same terminal where `demo_root` is set. The command uses a single example judge and the demo root’s credentials.

```bash
COLIVE_ROOT="$demo_root" uv run python -m lab_core.evaluation.run_eval \
  --run-id employer-demo-01 \
  --task colive/b2b-sales/employer-account-research \
  --judges gpt-5
```

For a workbench run, start at the checkout root with its regular `.env` and no alternate project root. Replace the example key with the ID shown by the workbench. Use the copied project if the task definition has since changed.

```bash
run_key="ui-b2b-sales-0123456789"
uv run python -m lab_core.evaluation.run_eval \
  --run-id "workbench/$run_key/project/results/$run_key" \
  --task colive/b2b-sales/employer-account-research \
  --judges gpt-5
```

That command resolves the output by its nested path and grades it against the checkout’s task. To use the exact copied rubric instead, set `COLIVE_ROOT="$PWD/results/workbench/$run_key/project"` for the command, use `--run-id "$run_key"` and supply judge credentials through the environment. The workbench does not copy the checkout’s `.env`.

## Interpret the report

Each current task has four criteria covering evidence, fit, contact handling and handoff. The first three reference the CSV. The last references the Markdown brief. The [scorer](../lab_core/evaluation/scoring.py) matches filenames, can attempt to match renamed files, and converts the relevant files to text. Missing all required output for a criterion yields a failure. Conversion or judge problems can yield an error. An error indicates incomplete grading.

| Mode | Files in the run directory | How to read them |
| --- | --- | --- |
| One judge | `scores.json` and `report.html` | Check each verdict and its explanation. `all_pass` requires every criterion to pass. |
| Two distinct judges | `scores_<judge>.json` for each judge, `scores_dual.json` and `report.html` on success | Compare disagreements. A grading error prevents a complete dual aggregate. |

Omitting `--judges` selects the pair defined in [run_eval.py](../lab_core/evaluation/run_eval.py), currently `claude-sonnet-4-6` and `gpt-5.5`. To choose a different pair, pass two distinct supported names after `--judges`.

If one judge passes three out of four criteria and the other passes four, `dual_criterion_pass` is 87.5%, `dual_all_pass_rate` is 50% and `all_pass` is false. Those numbers describe the written criteria. They do not measure lead conversion or contact accuracy.

## Compare runs

Use the same task revision, evidence, brief, search setting and judges. Change one variable at a time. Keep the commit SHA with the comparison. The checkout-level command below scans scored runs under its `results/` directory.

```bash
uv run python -m lab_core.evaluation.compare \
  --task colive/b2b-sales/employer-account-research
```

Open `results/comparisons/colive/b2b-sales/employer-account-research/comparison.html`. For an isolated root, set the same `COLIVE_ROOT` as in the runs. For each display label and task, the comparison tool keeps the lexicographically greatest run directory name. This ordering works for timestamp names. Random workbench keys can select an older run. Check the run IDs and judge configuration before interpreting the charts.

The inherited [sweep utility](../lab_core/utils/sweep.py) passes `--task` to the runner without `--use-case`. Colive tasks inherit the corresponding team instructions and default to search off. To compare public discovery runs, supply the profile and `--web-search` explicitly to the runner. Use the [original benchmark methodology](https://github.com/saurabhpm-bit/colive-b2b-outreacher/blob/60d8e0c1162216328a69a8e491bc033655c40d0a/docs/eval-strategies.md) for historical evaluation context.

# Contributing to Colive Research Desk

Start with the [developer guide](DEVELOPMENT.md). Use [a new team profile](docs/adding-a-use-case.md) for a new audience and policy, a sibling task for a different assignment, or a run brief for a temporary filter.

## Prepare a change

1. Start a focused branch from the latest `main`. Identify the team, example input, output and evidence a reviewer would use to accept the change.
2. Use fictional sample data. Follow [data handling](SECURITY.md) for real records, credentials, logs and screenshots.
3. Change the smallest shared surface that meets the need. A base prompt, adapter or sandbox change can affect every profile and the inherited legal tasks.
4. Keep the registry, active task instructions, expected output names, criterion references, reviewer guide and [CSV contract](docs/data-contracts.md) aligned. Preserve the original [MIT notice](LICENSE).

## Review by change type

| Change | What to include in the review |
| --- | --- |
| Documentation | Working relative links, commands that match the parser and a clear distinction between current features and proposals |
| Team profile or task | Example brief, data-gap behaviour, correct selector and task pairing, contact policy and expected output files |
| Workbench | File limits, visible team, search choice, isolation across team changes, errors and correct download names |
| Shared runner or tool | Impact on all four teams, disabled-tool behaviour, transcript contents and sandbox boundary |
| Evaluation | A comparable input, judge settings, criterion changes and interpretation of errors or disagreements |
| Dependency or packaging | [Project metadata](pyproject.toml), reviewed lockfile, required package data and the effect on local setup |

## Repository checks

The [Python checks](.github/workflows/python-checks.yml) and [offline suite](.github/workflows/validate-task-schema.yml) describe the repository’s automated checks. The locked sync depends on a current lockfile. See [dependency resolution](docs/operations.md#dependency-resolution). For Python or packaging work, the corresponding commands include

```bash
uv lock --check
uv sync --locked --extra app
uv run --no-sync ruff check .
uv run --no-sync ty check
uv run --no-sync pytest tests/ -v
uv build --wheel
uv run python scripts/check_wheel.py dist/lab_core-*.whl
```

For a focused check, run `uv run --locked --extra app python -m pytest -q tests/test_colive_workflows.py tests/test_colive_workbench.py`. The app extra enables Streamlit tests for every ordered pair of teams, including return visits. Tests use fictional records and scripted responses.

The offline suite checks task structure and shared infrastructure. It cannot establish the accuracy of a real prospect list. Optional live work requires configured providers. Use [the fictional example](docs/tutorial.md) to describe observed behaviour and [the evaluation guide](docs/eval-strategies.md) for score comparisons.

## Pull request handoff

Summarise the user-visible change, affected teams, evidence reviewed, checks actually performed and remaining limitations. Call out changes to model requests, external services, data retention, CSV fields or cost. If scores or model behaviour can change, record the impact in [CHANGELOG.md](CHANGELOG.md). Include how to reverse the change, especially when existing reports or exports depend on a field.

The [original contributor guide](https://github.com/saurabhpm-bit/colive-b2b-outreacher/blob/60d8e0c1162216328a69a8e491bc033655c40d0a/CONTRIBUTING.md) covers inherited benchmark conventions and upstream release procedures.

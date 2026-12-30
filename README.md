# Colive B2B Outreacher

Colive Research Desk helps four teams turn an approved set of documents or a public research brief into a CSV and a Markdown brief. A team member checks the evidence and decides who to contact. The application has no email sender, dialler or HubSpot connection.

[First run](docs/tutorial.md) · [Team workflows](docs/colive-use-cases.md) · [Developer guide](DEVELOPMENT.md) · [Add a use case](docs/adding-a-use-case.md) · [All docs](docs/README.md)

## Choose a workflow

| Team | CLI value | What the team reviews |
| --- | --- | --- |
| [VAS](tasks/colive/vas/brand-partner-research/instructions.md) | `vas` | Brands, resident benefits, partnership contacts and possible offers |
| [Talent Acquisition](tasks/colive/talent-acquisition/candidate-sourcing/instructions.md) | `talent-acquisition` | Role evidence and review questions from recruiter-approved records |
| [B2B Sales](tasks/colive/b2b-sales/employer-account-research/instructions.md) | `b2b-sales` | Employers with hiring or relocation signals and relevant housing buyers |
| [Graduate Living](tasks/colive/graduate-living/institution-partnership-research/instructions.md) | `graduate-living` | Higher education institutions, senior sponsors and housing operations contacts |

B2B Sales is the default. The [profile registry](lab_core/colive/use_cases.json) lists Bengaluru, Hyderabad, Pune and Mumbai. In the workbench, choose the workflow before adding the brief and files.

## Launch locally

From a source checkout, run the bootstrap once. It sets up Python dependencies, Pandoc, Podman and the sandbox image. The project supports Python 3.12 and 3.13. See [setup notes](docs/tutorial.md) for platform and lockfile details.

```bash
bash scripts/setup.sh
cp -n .env.example .env
```

Set the model and its provider key in your local `.env`. For public discovery, add `BRAVE_SEARCH_API_KEY`. Talent Acquisition uses recruiter-approved files only. Start the workbench with the app extra.

```bash
uv run --locked --extra app streamlit run app.py --server.address 127.0.0.1
```

Changing teams clears uploads, brief, settings and results, even when returning to a team. Only files uploaded during the current visit enter the run. Saved runs stay on disk.

Try the [fictional employer example](docs/tutorial.md#run-the-example-in-the-workbench) first. The workbench keeps local copies under `results/workbench/`. The configured model can receive document text. Public search sends queries to Brave when enabled. Read the [data handling guide](SECURITY.md) before using live records.

## Run from the terminal

For an example using a configured search key and a supported model, run

```bash
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case b2b-sales --web-search
```

For document-only runs, supply evidence and pass `--no-web-search`. A model connection is still required. Choose a team with `--use-case`. A `colive/...` task supplied alone inherits its team’s policies and defaults to search off. Mismatched selectors are rejected. See [configuration](docs/configuration.md) for the full selection logic.

Look in the printed run directory under `results/`. Compare the files in `output/` with the [expected columns and filenames](docs/data-contracts.md). The workbench and CLI do not grade outputs automatically. [Evaluation and reports](docs/eval-strategies.md) explains how to do that separately.

## Project origins

This project adapts the agent runner, model adapters, sandbox and evaluator from Harvey AI’s Legal Agent Benchmark. Colive’s workflows live under [tasks/colive](tasks/colive). The inherited legal examples are separate. The [MIT licence](LICENSE) includes the original Harvey AI copyright notice.

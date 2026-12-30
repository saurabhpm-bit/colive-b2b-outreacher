# Colive B2B Outreacher

A single research harness with four selectable Colive workflows: **VAS brand partnerships**, **Talent Acquisition**, **B2B employer housing sales**, and **B2B graduate living**. Switch workflows with one CLI option, `--use-case`.

The project keeps the upstream harness's model adapters, agent loop, sandbox, document handling, and evaluation/reporting structure. Colive task profiles, evidence rules, and deliverable schemas sit on top of that shared core.

## Choose a workflow

| Use case | Good for | Default task |
|---|---|---|
| `vas` | Brand/service partner leads for resident offers, amenities, and community value | `colive/vas/brand-partner-research` |
| `talent-acquisition` | Candidate shortlist from authorized ATS or recruiter-provided records | `colive/talent-acquisition/candidate-sourcing` |
| `b2b-sales` | Employer accounts that may need managed staff accommodation | `colive/b2b-sales/employer-account-research` |
| `graduate-living` | Colleges/universities and leadership or operations contacts for student housing | `colive/graduate-living/institution-partnership-research` |

The default city scope is Bengaluru, Hyderabad, Pune, and Mumbai. If you omit both `--task` and `--use-case`, the runner starts with the B2B Sales profile. Edit `lab_core/colive/use_cases.json` to change profile context, buyer functions, contact rules, or default workflows.

## Quick start

1. Install Python 3.12, `uv`, and Podman. Then run the existing setup:

   ```bash
   bash scripts/setup.sh
   ```

2. Copy `.env.example` to `.env`. Add the model provider key you use. For optional public web research in VAS, B2B Sales, or Graduate Living, add a Brave Search API key as `BRAVE_SEARCH_API_KEY=...`. Keep `.env` private.

3. Add approved task inputs to that workflow's `documents/` folder. TA runs must use recruiter-authorized candidate records only. Do not commit real candidate or prospect data.

4. Run the chosen workflow:

   ```bash
   uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case b2b-sales
   ```

   Replace `b2b-sales` with `vas`, `talent-acquisition`, or `graduate-living`. A custom task can be run with `--task colive/.../your-task`. Use `--no-web-search` to disable optional web research.

5. Review the run folder under `results/`. Outputs are written to `output/`, and `config.json`, `transcript.jsonl`, and `metrics.json` record how the run was configured and what it did.

More setup and policy detail: [Colive use-case switch](docs/colive-use-cases.md).

## Open the local workbench

The Streamlit workbench provides the use-case selector, city and brief fields, approved file uploads, run button, CSV preview, and downloads.

```bash
uv sync --extra app
uv run --extra app streamlit run app.py
```

It runs locally and stores uploads and run artifacts under the ignored `results/workbench/` folder. The selected model provider processes the uploaded content. Review the contact and evidence policy before uploading candidate or prospect records.

## Research and contact policy

Search results are discovery leads, not verified facts. Final outputs should label evidence, source URLs, checked dates, confidence, and unknowns. The workflows may use only business contact routes published for business use; they must not guess email addresses or phone numbers. The Talent Acquisition profile has no public web-search tool and must use only authorized candidate inputs.

The runner produces research, lead sheets, and draft outreach material. It does not send emails, place calls, or write to a CRM.

## Inherited benchmark material

This repository began as a legal-task benchmark. The existing benchmark engine and legal example corpus are retained for compatibility and regression work; those legal tasks are not Colive lead sources. Colive's default tasks are isolated under `tasks/colive/`.

The inherited MIT license and its copyright notice are preserved. Refer to [LICENSE](LICENSE) for the exact terms.

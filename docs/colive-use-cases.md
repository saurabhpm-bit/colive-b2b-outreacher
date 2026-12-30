# Colive use-case switch

The harness uses one runner and one model interface. If you omit both `--task` and `--use-case`, it defaults to B2B Sales. Select a profile with `--use-case`; the profile supplies its default task, goals, target roles, city scope, research instructions, and contact rules.

| Switch | Default workflow | What it researches | Web search |
|---|---|---|---|
| `vas` | Brand partner research | Brands and service partners for resident benefits, property services, and community offers | Optional |
| `talent-acquisition` | Candidate sourcing | Candidates from recruiter-authorized ATS/export or approved task documents | Disabled |
| `b2b-sales` | Employer account research | Employers with hiring, expansion, relocation, or project workforce signals | Optional |
| `graduate-living` | Institution partnership research | Colleges/universities and senior or operational accommodation stakeholders | Optional |

## Run a profile

```bash
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case vas
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case talent-acquisition
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case b2b-sales
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case graduate-living
```

A specific workflow can still be selected with `--task`, which overrides the profile's default task while retaining that profile's contact and research policy. The four defaults are under `tasks/colive/`.

## Web search

For the three business/institution profiles, configure `BRAVE_SEARCH_API_KEY` in the local `.env` file to make the `web_search` tool available. Set `--no-web-search` to keep a run offline. The Talent Acquisition profile disables the tool even if a key is present. Search runs from the host runner; the task sandbox remains network-isolated. Results contain titles, URLs, and snippets and must be treated as discovery leads until a human verifies the source page.

Never commit `.env`, API keys, candidate exports, or live prospect data. Keep `.env.example` as the safe setup template. The runner does not send messages, call prospects, or write to HubSpot.

## Contact and evidence rules

- VAS, B2B Sales, and Graduate Living may record business contact routes published for business use, with source URLs and a verification status.
- Do not guess an email address from a naming pattern or infer a phone number.
- Prefer official company/institution pages for named roles and work contact details.
- TA uses only authorized candidate records supplied to the run. Do not use web search or enrich candidate personal contact details.
- Label facts, hypotheses, and unknowns distinctly; preserve enough source evidence for a human to validate the lead.

See each task's `instructions.md` and `documents/README.md` for its intake requirements and output shape.

## Local workbench

```bash
uv sync --extra app
uv run --extra app streamlit run app.py
```

The local workbench exposes the same profile switch and writes run artifacts under the ignored `results/workbench/` directory. It does not connect to CRM or send outreach.

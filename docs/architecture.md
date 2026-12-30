# Architecture

Colive B2B Outreacher is a filesystem-first research harness. It has no CRM database or outreach sender: tasks and approved source packets live under `tasks/`, run artifacts under `results/`, and the evaluator produces reports from deliverables.

## One harness, four profiles

The `--use-case` selector loads the profile from `lab_core/colive/use_cases.json`. A profile chooses a default task and supplies research context, buyer roles, cities, and contact rules.

| Profile | Default workflow | Public web search |
|---|---|---|
| `vas` | Brand and service partner research | Optional |
| `talent-acquisition` | Candidate sourcing from authorized inputs | Disabled |
| `b2b-sales` | Employer account research | Optional |
| `graduate-living` | Institution partnership research | Optional |

The user may override a profile's default task with `--task`; the profile's contact policy still applies.

## Run path

```text
profile + task.json + approved documents
                 |
                 v
       model adapter + agent loop
                 |
       workspace tools + optional
       host-side public web search
                 |
                 v
    results/<run-id>/output + metrics
                 |
          evaluation reports
```

The agent workspace remains in a Podman sandbox. Filesystem and shell operations route through the sandbox; the optional `web_search` tool is executed by the host runner using a configured Brave Search key and returns public result titles, URLs, and snippets. Candidate sourcing never receives that tool. Search results are discovery leads and should be verified on official source pages.

## Task model

Each default Colive workflow is under `tasks/colive/<use-case>/<workflow>/` and contains a `task.json`, inline task instructions, and a `documents/` intake folder. Tasks define outputs and scoring criteria. Keep real prospect and candidate data out of the public repository.

## Existing engine

Model adapters, tool-call loop, transcript and token metrics, sandboxed document handling, rubric evaluation, reports, comparisons, and sweeps are shared infrastructure. The legacy legal-task corpus remains in its existing directories for compatibility; it is not used as Colive prospect data.

## Privacy and actions

The runner generates research artifacts and draft outreach copy. It does not send messages, place calls, or write to HubSpot. Contact policies are profile-specific: business contacts must be publicly published for business use, while Talent Acquisition uses only recruiter-authorized candidate records and does not enrich personal contact details.

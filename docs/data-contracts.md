# Task and output contracts

[Developer guide](../DEVELOPMENT.md) · [Team workflows](colive-use-cases.md) · [Add a use case](adding-a-use-case.md)

## What a task supplies

Each [Colive task](../tasks/colive) has a `task.json` and a `documents/` directory. The `instructions.md` beside it helps people prepare and review a run. The `documents/README.md` inside the mount is visible to the agent and contains intake guidance. A README alone supplies no lead evidence.

| Key | How it is used |
| --- | --- |
| `title` | Required by validation and used to give the judge context. |
| `instructions` | Required key. Use a non-empty string with the assignment, exact filenames, columns and missing-evidence behaviour. The UI appends the brief here. |
| `work_type`, `tags` | Discovery metadata. Current Colive tasks use `research`. |
| `deliverables` | Inventory of expected outputs. Current entries map each filename to itself. The runner does not include this map in the model’s task instructions. |
| `criteria` | Required non-empty list. Give each entry a unique `id`, descriptive `title`, `match_criteria` with pass and fail conditions, and a `deliverables` array of relevant filenames. Scoring uses the criterion-level filenames. |
| `docs_dir` | Optional task-relative input directory. Keep workbench tasks self-contained. The UI only copies the selected folder and stages uploads under `documents/`. |

The [validator](../lab_core/evaluation/run_eval.py) checks required keys before [load_task](../lab_core/harness/run.py) considers reading `instructions.md`. A missing `instructions` key fails validation. An empty value can trigger the fallback on the CLI. In the workbench an appended brief can replace that fallback. Keep the complete assignment inline.

## Expected outputs

The headers below follow the inline instructions in each linked task. They are prompt requirements. The workbench previews generated CSVs without enforcing these column names, types or ordering. Current assignments describe the outputs without reliably specifying both filenames in their prompt text. Include the filenames in the run brief when they matter.

### VAS brand partnerships

[Task definition](../tasks/colive/vas/brand-partner-research/task.json) · [Reviewer notes](../tasks/colive/vas/brand-partner-research/instructions.md)

Expect `vas-leads.csv` (16 columns) and `vas-account-brief.md`.

```csv
priority,company,category,city_coverage,fit_rationale,partnership_signal,contact_name,contact_title,work_email,work_phone,public_contact_route,source_url,checked_date,confidence,verification_status,next_step
```

Use `company` for the brand or business and `city_coverage` for the supported geography. Describe resident value in `fit_rationale` and evidence that the brand can partner in `partnership_signal`. A generic enquiry page belongs in `public_contact_route`.

### Talent Acquisition

[Task definition](../tasks/colive/talent-acquisition/candidate-sourcing/task.json) · [Reviewer notes](../tasks/colive/talent-acquisition/candidate-sourcing/instructions.md)

Expect `candidate-shortlist.csv` (9 columns) and `recruiter-review-brief.md`.

```csv
candidate_reference,candidate_name_if_supplied,target_role,relevant_experience,role_match,evidence_references,job_related_strengths,missing_information,recruiter_review_questions
```

Keep `candidate_reference` stable across the CSV and recruiter brief. Cite the file and record in `evidence_references`. Document only job-related evidence and gaps. Names are optional when supplied. If the job brief is missing, the current assignment requests an intake checklist. A header-only sheet and the checklist in the brief are a useful convention in that case.

### B2B Sales

[Task definition](../tasks/colive/b2b-sales/employer-account-research/task.json) · [Reviewer notes](../tasks/colive/b2b-sales/employer-account-research/instructions.md)

Expect `employer-leads.csv` (20 columns) and `employer-account-brief.md`.

```csv
priority,company,industry,city,workforce_or_project_signal,signal_date,evidence_summary,likely_buyer_function,contact_name,contact_title,work_email,work_phone,public_contact_route,source_url,checked_date,fit_score,confidence,verification_status,conversation_opener,next_step
```

Use `signal_date` for when the hiring, transfer or project event occurred, and `checked_date` for the source review. `likely_buyer_function` may be a reasoned hypothesis. A role hypothesis does not justify populating `contact_name`. The task specifies no numeric scale or weights for `fit_score`. Define the scale in the brief before comparing scores.

### B2B Graduate Living

[Task definition](../tasks/colive/graduate-living/institution-partnership-research/task.json) · [Reviewer notes](../tasks/colive/graduate-living/institution-partnership-research/instructions.md)

Expect `institution-leads.csv` (19 columns) and `institution-partnership-brief.md`.

```csv
priority,institution,institution_type,city,student_or_program_evidence,accommodation_signal,senior_sponsor_name,senior_sponsor_role,operational_owner_name,operational_owner_role,work_email,work_phone,official_contact_route,source_url,checked_date,fit_rationale,confidence,verification_status,next_step
```

Keep the sponsor and operational owner separate. The CSV has one email and phone pair. Identify the owner of the published route in the brief. If attribution is unclear, use `official_contact_route` and leave individual contact fields blank. Use the brief to cite separate leadership and accommodation sources.

## Recommended handoff conventions

Use these conventions in a brief or as requirements for a future validator. Existing runs can vary.

- Use UTF-8 CSV with one header and one row per subject and relevant location. Quote values containing commas, line breaks or double quotes. Preserve phone numbers and candidate references as text when importing.
- Keep unknown contact fields empty. Use ISO dates (`YYYY-MM-DD`) where known. Record a verification date only for a check actually performed.
- For business workflows, use `verified` for a business route a reviewer checked at its source, `needs_review` for an unconfirmed source and `unavailable` when there is no supported route. Mark snippet-only claims for review. The tool cannot independently verify a page.
- Keep the strongest source in `source_url`. Use a stable organisation and city reference in the brief to attach other sources, contradictory evidence, exclusions or open questions. For a file-only claim, cite the supplied record in the brief and leave an unavailable URL blank.
- When nothing qualifies, prefer a header-only sheet plus the reason and next evidence needed. A run with no qualifying rows can still be a useful result.

A future automated export should compare each header to its task version, reject unexpected personal fields, preserve the original file for review and distinguish a missing sheet from an intentionally empty one. See [integration design](integrations.md).

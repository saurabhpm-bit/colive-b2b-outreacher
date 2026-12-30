# Choosing a Colive workflow

[Start the workbench](tutorial.md) · [Profile settings](configuration.md) · [Expected CSVs](data-contracts.md) · [Add a workflow](adding-a-use-case.md)

Use the team selector to choose the decision you need to make. Each link below opens the team’s intake notes, example brief and handoff checklist.

| Workflow | Decision | Public search |
| --- | --- | --- |
| [VAS](../tasks/colive/vas/brand-partner-research/instructions.md) | Which brand could offer a benefit residents will use, and who owns partnerships? | Optional |
| [Talent Acquisition](../tasks/colive/talent-acquisition/candidate-sourcing/instructions.md) | Which job requirements have evidence in each approved application, and what should the recruiter clarify? | Disabled |
| [B2B Sales](../tasks/colive/b2b-sales/employer-account-research/instructions.md) | Which employer has a credible reason to house staff, when, and who could sponsor it? | Optional |
| [Graduate Living](../tasks/colive/graduate-living/institution-partnership-research/instructions.md) | Which institution may need off-campus housing, and who approves and manages it? | Optional |

## Workbench

1. Select the team first. Switching teams clears uploads, the brief and displayed results and restores default cities, model and search settings. Switching back starts fresh too. Saved runs stay on disk.
2. Choose among Bengaluru, Hyderabad, Pune and Mumbai. Name the locality, scope, time window and exclusions in the brief. A city choice guides the model. Review the actual rows for compliance.
3. Add approved files. The workbench accepts CSV, XLSX, DOCX, PDF, PPTX and TXT up to 20 MiB per file. The workbench stages only the selected task definition and files uploaded during this visit.
4. Check the model and public search setting. Search can start enabled if a Brave key is configured. For private packets, switch it off. The selected model may still process supplied text.
5. Click **Run research**. Review the CSV and Markdown brief together. The workbench lets you download every top-level output file. The [operations guide](operations.md) explains how to recover a previous run.

## Terminal equivalents

Use one command at a time with an authorised model. These examples expect evidence already in the selected task’s `documents/` directory. Use a [private task copy](tutorial.md#run-the-same-example-from-the-cli) with live data.

```bash
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case vas --no-web-search
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case talent-acquisition --no-web-search
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case b2b-sales --no-web-search
uv run python -m lab_core.harness.run --model openai/gpt-5 --use-case graduate-living --no-web-search
```

For public research on brands, employers or institutions, replace `--no-web-search` with `--web-search` after configuring the key. The switch makes the search tool available. It does not guarantee that the model will use it or open any page. For TA, supply a job brief and recruiter-authorised records.

## Review a row before handing it over

- Identify the evidence for the organisation, relevant event, city and role. Keep the source date separate from the review date.
- For business leads, confirm a named contact’s title and work details on an official page. A general office number or enquiry form can be useful even when the decision-maker’s details are unavailable. Never derive a contact from a naming pattern.
- For TA, keep the record reference and relevant evidence in the recruiting workflow. Leave candidate phone numbers and personal email addresses out of the output.
- Describe the next question a person should ask. A draft opener, high fit score or passing rubric does not establish consent, demand or a completed contact.

The current product ends at human review. [Integration options](integrations.md) describes possible future handoffs.

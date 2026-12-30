# Add a use case without duplicating the runner

[Developer guide](../DEVELOPMENT.md) · [Profile reference](configuration.md) · [Task contract](data-contracts.md)

Choose the smallest change that matches the request.

| Request | Approach |
| --- | --- |
| “Only look at Whitefield employers this week” | Change the workbench city and brief for this run. |
| “Give B2B Sales a separate relocation-agency report” | Create a sibling task under `tasks/colive/b2b-sales/`. Keep the same team rules and select the task explicitly on the CLI. |
| “Give Property Partnerships its own target audience, evidence and default report” | Add a new profile and task, as shown below. |
| “Check the CRM before presenting a lead” | Implement a controlled [integration](integrations.md). A profile field alone cannot provide service access. |

## Example fifth workflow

Property Partnerships is an illustrative extension. The live registry still has four teams. In this example, a reviewer decides whether to request a site assessment. The key distinction is between evidence that a building is available and evidence its owner is interested in a management agreement.

### 1. Register the profile

In [use_cases.json](../lab_core/colive/use_cases.json), merge the following member into the existing `use_cases` object. Keep the top-level `default` as `b2b-sales` and preserve the other profiles. The example includes braces so it can be read as a standalone JSON object.

```json
{
  "property-partnerships": {
    "label": "Property partnerships",
    "purpose": "Identify building owners or operators open to a managed housing partnership.",
    "default_task": "colive/property-partnerships/building-research",
    "cities": [
      "Bengaluru",
      "Hyderabad",
      "Pune",
      "Mumbai"
    ],
    "buyer_roles": [
      "Asset Manager",
      "Leasing Head",
      "Property Owner"
    ],
    "web_search_allowed": true,
    "system_context": "Review managed living opportunities. Separate evidence of a building’s location and capacity from any claim that the owner wants a partnership. Look for an asset manager, leasing head or owner representative.",
    "contact_policy": "Record only published business routes with evidence. Leave personal or inferred contact details blank. Every lead needs human review."
  }
}
```

The ID becomes the CLI choice, and the label becomes the workbench option. Restrict the first exercise to the supplied packet by disabling search. For a new workflow that must never search, set `web_search_allowed` to `false` and review the workbench’s candidate-specific message for disabled search.

### 2. Add a self-contained task

Create `tasks/colive/property-partnerships/building-research/` with a `documents/` subfolder. Use this example as `task.json`. The task path after `tasks/` must match `default_task` exactly.

```json
{
  "title": "Identify possible managed housing buildings",
  "work_type": "research",
  "tags": [
    "colive",
    "property-partnerships"
  ],
  "instructions": "Use only supplied records or enabled public search. Focus on Bengaluru, Hyderabad, Pune and Mumbai, respecting any narrower city brief. Write buildings.csv with exactly these columns in order: building,city,capacity_evidence,interest_evidence,business_route,source,review_status. Write site-brief.md with the strongest evidence, unknowns and one site assessment question per building. Cite the supplied record or public source. Flag search snippets for review. Never infer interest from vacancy or invent names, capacity or contact details. If no record qualifies, write the header only and explain what is missing in the brief.",
  "deliverables": {
    "buildings.csv": "buildings.csv",
    "site-brief.md": "site-brief.md"
  },
  "criteria": [
    {
      "id": "SITE-001",
      "title": "Separate capacity from partnership interest",
      "deliverables": [
        "buildings.csv"
      ],
      "match_criteria": "PASS if the sheet has the requested header and separates sourced capacity from any documented owner interest, leaving unsupported values blank. FAIL if an available building is presented as a willing partner without evidence."
    },
    {
      "id": "SITE-002",
      "title": "Traceable route and useful next question",
      "deliverables": [
        "buildings.csv",
        "site-brief.md"
      ],
      "match_criteria": "PASS if each populated route is an attributed business channel, gaps are explicit and the brief asks a specific site question, or the empty sheet has a documented reason. FAIL if a private route is inferred, the brief is missing or a contact is claimed without a source."
    }
  ]
}
```

Keep filenames in the actual assignment. The agent will not receive the rubric as instructions. Use criterion-level file lists so a judge receives the material needed for each decision.

### 3. Add the two Markdown files

For `documents/README.md`, write a short intake note for the person preparing records. The agent can also read it. A suitable starting point is

```markdown
# Property research inputs

Include an approved site inventory, the city and dated evidence for capacity.
Identify which records state an owner’s interest in managed living.
Keep private owner records and live contact lists outside the repository.
```

For `instructions.md` beside `task.json`, give the reviewer a goal, example brief and acceptance rule.

```markdown
# Property partnership review

Use the property-partnerships profile. The active assignment is in task.json.

Ask for buildings in Pune with documented capacity. Flag sites without
confirmed owner interest. Review buildings.csv and site-brief.md together.
A vacancy listing cannot establish the owner's willingness to partner.
```

For a sample input, use a local text file with “Fictional site P1, Pune. The inventory lists 80 rooms. Owner interest and business contact route are unknown.” A useful answer preserves the 80-room observation, leaves unsupported fields empty and asks who can confirm the operating model. Do not convert rooms into beds without supporting data.

### 4. Expose the workflow

- Restart Streamlit after editing the registry. The selector and CLI choices are derived from the registry. No new adapter, runner or team-specific page is needed for this example.
- Check the instructions and the disabled-search message in [app.py](../app.py). Run the [switch tests](../tests/test_colive_workbench.py) to check both directions with each existing team.
- Add a fictional row to `SAMPLE_ROWS` in the [runner tests](../tests/test_colive_workflows.py). Align the header extraction and deliverable assertions with the new task’s output contract.
- Update the [README](../README.md), [use-case guide](colive-use-cases.md), [column reference](data-contracts.md) and [change history](../CHANGELOG.md) when shipping the workflow.
- A new data source, file type, CRM action or mandatory output validator needs code. Describe the new execution boundary and failure behaviour in [architecture](architecture.md) and [data handling](../SECURITY.md).

### 5. Review before release

After adding the example locally, select **Property partnerships** in the workbench and upload the fictional site file with public search off. For the equivalent CLI run, place that file in the task’s documents folder. If using a private copy, set `COLIVE_ROOT` to the root of that copy and supply the model key there or in the environment.

```bash
uv run python -m lab_core.harness.run --model openai/gpt-5 \
  --use-case property-partnerships --no-web-search
```

Confirm that `config.json` records the intended team, task and search state. Compare both deliverables to the example. Review the four existing workflows for changes to prompts or search availability. Include the data-gap case in the handoff and use [evaluation](eval-strategies.md) for comparable runs.

## Add a second task to an existing profile

For a relocation-agency workflow, create `tasks/colive/b2b-sales/relocation-agency-research/` with the same file structure. Replace the assignment, deliverables and criteria with agency-specific ones. After creating it, select the existing profile **and** the new task together.

```bash
uv run python -m lab_core.harness.run --model openai/gpt-5 \
  --use-case b2b-sales --task colive/b2b-sales/relocation-agency-research \
  --no-web-search
```

The workbench will still launch the profile’s `default_task`. To make the sibling the primary workflow, change that field. To let users choose both tasks in the workbench, add an explicit allowed task list per profile, surface a second selector and validate the pairing in the runner. This second selector is a proposed enhancement.

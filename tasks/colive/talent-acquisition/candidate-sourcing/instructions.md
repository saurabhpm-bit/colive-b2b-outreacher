# Talent Acquisition

[Team guide](../../../../docs/colive-use-cases.md) · [Input packet](documents/README.md) · [Live assignment and rubric](task.json) · [CSV columns](../../../../docs/data-contracts.md#talent-acquisition)

Use the `talent-acquisition` profile for this task. These notes are for the operator and reviewer. The current runner reads the non-empty `instructions` field in `task.json`.

## Research goal

Help a recruiter review approved applications, referrals or ATS records against a role brief. Compare documented experience against role requirements. Cite file and record IDs. Leave decisions and follow-up to a recruiter.

## Inputs

A job brief with essential criteria and recruiter-approved candidate records. Keep a stable candidate reference and include only role-relevant evidence. Use fictional records for development.

Public web search is disabled. Select TA before uploading authorised records. Switching workflows clears the active form and results. Saved run files remain on disk.

## Example workbench brief

> Compare the supplied Bengaluru property operations applications with the attached role brief. Cite evidence for team management and resident escalation experience. List open questions for each record. Save the sheet as candidate-shortlist.csv and the brief as recruiter-review-brief.md.

## Handoff

| Deliverable | What to check |
| --- | --- |
| `candidate-shortlist.csv` | Use the [expected header](../../../../docs/data-contracts.md#talent-acquisition). Keep one traceable reference per candidate and tie each claim to a supplied record. |
| `recruiter-review-brief.md` | A recruiter checklist, the criteria with missing evidence and neutral follow-up questions. Avoid inferring sensitive traits or making hiring decisions. |

An applicant’s job title alone does not establish team size or escalation ownership. Ask for evidence. Exclude personal phone, email and unrelated attributes. If the role brief is absent, return an intake checklist. If records are absent, identify the gap and avoid invented candidates.

Recruiters review the output before any action.

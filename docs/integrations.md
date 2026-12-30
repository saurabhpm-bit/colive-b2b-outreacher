# Extending research and CRM handoff

[Developer guide](../DEVELOPMENT.md) · [Architecture](architecture.md) · [Security](../SECURITY.md)

## Available today

- **Model adapters** implement [ModelAdapter](../lab_core/harness/adapters/base.py). [create_adapter](../lab_core/harness/run.py) routes agent model identifiers. [Judge](../lab_core/evaluation/judge.py) has its own supported-provider map.
- **Document intake** accepts local files. The workbench stages uploads in an isolated task copy. There is no live ATS or CRM import.
- **Public discovery** uses [ToolExecutor](../lab_core/harness/tools.py) to query Brave on the host. The current implementation requests India and English, caps each call at ten results and uses a 20-second HTTP timeout. It returns titles, URLs, snippets and age hints. It has no full-page retrieval or email verification step.
- **Handoff** consists of downloadable files. The product has no HubSpot client, automatic company enrichment, dialler or email sender.

Everything below is a design proposal. Confirm actual account settings, access scopes and team ownership before implementing a connector.

## Add a model or a research tool

For a new provider, implement `chat` and the three message builders for system, user and tool results. Preserve provider tool-call IDs, token counts and finish metadata. Review `complete_json` for grading support. Register the agent prefix or bare name in the runner and [provider routing](../lab_core/harness/adapters/providers.py). Register judge support separately only if it can reliably return the expected verdict format.

For an additional research tool, define its parameters and response in the tool layer. Resolve its permission from the active profile, explicit user choice and available credentials. Check that decision both when listing tools and when dispatching a call. Keep credentials on the host. Return a bounded result, source, retrieval time and actionable error state. Treat retrieved material as untrusted evidence. Log counts and status without placing tokens in the transcript.

Before adding company enrichment, decide how to represent multiple sources. A useful record ties a field to its value, source URL or input reference, observed date and reviewer status. Preserve conflicting entries for review. Never silently convert a generic enquiry line into a named person’s direct number.

## Proposed HubSpot pilot

Start with B2B Sales. Use a read-only preview to measure matching accuracy before implementing writes. Keep the proposed connector outside the model’s tool loop so the person reviewing the data controls the final action.

| Stage | Proposed behaviour | Reason to pause a record |
| --- | --- | --- |
| Validate | Compare the reviewed file with its versioned header. Require a source and an eligible business workflow. | TA record, unsupported fields or absent evidence |
| Match | Use a verified domain or existing CRM identifier for the organisation. Compare confirmed business email for a person. | Only a company name is available, multiple matches exist or a shared inbox has been mistaken for a person |
| Preview | Show existing and proposed values, owner, source and the reason for creating or updating each record. | Existing verified data conflicts, ownership is unresolved or the record has a suppression flag |
| Apply | Submit only the reviewed selection. Persist the destination ID and a stable operation identifier to avoid duplicate submissions. | Required mapping or permission is missing |
| Reconcile | Keep per-row outcomes and retry only eligible failed rows. | An uncertain write requires a lookup before retrying |

The current CSVs lack a canonical organisation domain and CRM ID. Add these as reviewed fields in a later schema or collect them in the matching screen. An article URL may belong to a publisher. Do not derive the employer domain from it.

### Candidate field mapping for discussion

| Current field | Proposed destination | Open decision |
| --- | --- | --- |
| `company` or `institution` | Organisation name | Existing company match and treatment of campuses or branches |
| `city` or `city_coverage` | Research geography | Decide whether to store service coverage separately from registered address |
| `contact_name`, `contact_title`, `work_email`, `work_phone` | Verified work contact associated with the organisation | Confirm identity and ownership of the route first |
| `source_url`, `checked_date`, `verification_status` | Evidence record or approved properties | Agree on property names, allowed values and reviewer |
| `conversation_opener`, `next_step` | Review note or proposed follow-up | Identify the owner and prevent automatic sends |

Confirm the internal property names in the target HubSpot account. Graduate Living can involve two different people and a shared office. Resolve each relationship separately. Recruiting needs its own authorised destination and permission model.

## Moving beyond a local pilot

Add authenticated users and team-specific file access before sharing a hosted instance. Move long runs into an isolated worker with status, timeouts and cancellation. Define retention for uploads, outputs, transcripts and any backups. Track review outcomes such as qualified accounts, confirmed business routes, duplicates and unsupported claims by workflow. Compare these with rubric results before expanding automation.

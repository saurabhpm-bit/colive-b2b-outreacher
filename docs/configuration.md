# Profiles, environment and runner options

[Developer guide](../DEVELOPMENT.md) · [Add a use case](adding-a-use-case.md) · [Profile JSON](../lab_core/colive/use_cases.json)

## How the runner chooses a task

| CLI arguments besides `--model` | Active profile | Task used |
| --- | --- | --- |
| Neither selector | Registry `default`, currently `b2b-sales` | Default task of that profile |
| `--use-case vas` | `vas` | `colive/vas/brand-partner-research` |
| `--use-case vas --task colive/vas/brand-partner-research` | `vas` | The explicit task |
| `--task colive/vas/brand-partner-research` alone | None | The explicit task runs without Colive profile text, Colive system rules or the search tool |

Use `--use-case` for every Colive agent run. The runner permits a task from a different profile with an explicit `--task`. The selected **profile** then governs search access. Keep the task and profile aligned, especially with candidate data. The evaluator has its own `--task` argument and does not run the agent.

## Profile fields

The [loader](../lab_core/colive/use_cases.py) reads a JSON object with two keys. `default` names an existing entry in `use_cases`. Each key under `use_cases` is a stable CLI identifier. The UI preserves registry order. Use the actual JSON boolean values `true` and `false`.

| Field | Type | Current consumer |
| --- | --- | --- |
| `label` | string | Workbench selector, last-run label and first user message |
| `purpose` | string | Workbench description |
| `default_task` | string | Task path relative to `tasks/`, without `task.json`. Both entry points resolve it. |
| `cities` | array of strings | Workbench choices and initial selection. Only a non-empty selection appends city text to the copied task. |
| `buyer_roles` | array of strings | Reference data. The runner does not insert this list in the prompt. Include essential roles in the assignment or context. |
| `system_context` | string | Included in the first user message despite its field name |
| `contact_policy` | string | Included in the first user message. This text guides the model. There is no automatic contact filter on export. |
| `web_search_allowed` | boolean | Determines eligibility for the UI control and runner tool. Absence disables search. A quoted string such as `"false"` is truthy in Python. |

There is no full profile schema validator. Keep the registry and the task instructions consistent, particularly for cities and roles. Changing `COLIVE_ROOT` redirects tasks, results and `.env`. The registry and shared prompts still come from the imported package.

## Public search

| Profile allows search | Brave key available | CLI choice | Result |
| --- | --- | --- | --- |
| Yes | Yes | Omitted or `--web-search` | Search tool available. The model decides whether to call it. |
| Any | Any | `--no-web-search` | Tool disabled |
| No | Any | Omitted | Tool disabled |
| Yes | No | Omitted | Tool disabled |
| No, or no active profile | Yes | `--web-search` | Argument error |
| Any | No | `--web-search` | Argument error for missing key |

In the current workbench, eligible profiles start with search checked when a key exists. Uncheck it for internal documents. TA has `web_search_allowed: false`. Search is disabled in both the model’s tool definitions and executor dispatch when the runner resolves it to off. The separate model API still operates.

## Environment

[paths.py](../lab_core/paths.py) looks for a root in this order — `COLIVE_ROOT`, legacy `LAB_ROOT`, then the source checkout. Set an alternate root **in the shell** before launch. The loader reads simple `KEY=value` lines from that root’s `.env`. Existing process variables win. Restart the Streamlit server after changing existing keys.

| Name | Meaning |
| --- | --- |
| `COLIVE_MODEL` | Initial workbench model, default `openai/gpt-5`. The CLI always requires `--model`. |
| `OPENAI_API_KEY` | Credential for the OpenAI provider used in the examples |
| `ANTHROPIC_API_KEY` | Credential for Anthropic runs or judges |
| `GOOGLE_API_KEY` | Google credential slot in the [template](../.env.example). The Google adapter uses its SDK’s client configuration. |
| `BRAVE_SEARCH_API_KEY` | Optional credential for host-side public search |
| `COLIVE_ROOT` / `LAB_ROOT` | Alternate project data root. The workbench itself stages files relative to `app.py` and sets the child’s root explicitly. |

Only configure credentials for the services you choose. The agent and judges can have different providers. The default judge pair uses Anthropic and OpenAI.

## CLI controls

Use `uv run python -m lab_core.harness.run --help` for the installed options. The [runner](../lab_core/harness/run.py) accepts these controls in addition to the selectors.

| Option | Default and effect |
| --- | --- |
| `--run-id` | Generated automatically. Choose a fresh relative name to avoid mixing files. |
| `--max-turns`, `--shell-timeout` | 200 agent turns and 60 seconds per shell command. The UI wraps the full subprocess in a separate 60-minute timeout. |
| `--max-result-chars` | No truncation by default. A positive limit keeps the start and end of long tool results. |
| `--temperature`, `--reasoning-effort` | 0.0 and unset. Provider support varies. |
| `--skills` | Loads all bundled manuals by default. Supply names to narrow them or use the flag alone to omit them. |
| `--sandbox-image` | `lab-sandbox:latest`. A custom image must provide the expected tools and parsers. |
| `--no-enable-finish` | Removes the explicit completion tool and its guidance. |

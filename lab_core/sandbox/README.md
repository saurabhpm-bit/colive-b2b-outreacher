# Colive execution sandbox

[Architecture](../../docs/architecture.md) · [Data handling](../../SECURITY.md) · [Implementation](sandbox.py)

Each agent run starts a Podman container. The [runner](../harness/run.py) gives it a read-only research packet, scratch space and a directory for final deliverables. The [tool executor](../harness/tools.py) uses this workspace for `bash`, `read`, `write`, `edit`, `glob` and `grep`.

## Mounts

| Container path | Host source | Access |
| --- | --- | --- |
| `/workspace` | Run’s `workspace/` directory | Read and write. Default shell working directory. |
| `/workspace/documents` | Task’s `documents/` or configured `docs_dir` | Read only. The UI stages uploaded files in its private task copy. |
| `/workspace/output` | Run’s `output/` directory | Read and write. Save final files here for download and grading. |

The workspace mounts first. The document and output mounts overlay its child paths. The agent sees container paths. File parsing for PDF, Word, PowerPoint and Excel uses [parse-doc](parsers/parse_doc.py) in the container. The separate evaluator converts submitted deliverables on the host.

## Defaults and external calls

[Sandbox](sandbox.py) defaults to no network, two CPUs, 2 GB of memory, a 256-process limit and a 60-second default timeout for commands. Podman runs with capabilities dropped and no new privileges. See the implementation for platform-specific user mapping.

The host coordinates provider API calls and, when permitted, `web_search`. Public search does not give shell commands network access. A disabled search tool still leaves the model API active. Review [profile restrictions](../../docs/configuration.md) when introducing another tool.

## Image and lifecycle

[Setup](../../scripts/setup.sh) attempts to pull `ghcr.io/harveyai/lab-sandbox:latest` and tag it as `lab-sandbox:latest`. The fallback builds the [Dockerfile](Dockerfile) locally. Use `--sandbox-image` to select an existing compatible image.

```python
from pathlib import Path

from lab_core.sandbox.sandbox import Sandbox

run = Path("results/sandbox-example")
with Sandbox(
    documents_dir=Path("tasks/colive/vas/brand-partner-research/documents"),
    output_dir=run / "output",
    workspace_dir=run / "workspace",
) as sandbox:
    result = sandbox.exec("ls /workspace/documents", timeout=10)
    print(result.stdout)
```

The context manager stops the container on exit. Host files persist. For interrupted runs, see [operations](../../docs/operations.md#incomplete-or-long-runs).

The inherited design draws on [Inspect AI](https://inspect.aisi.org.uk/sandboxing.html) and [HAL Harness](https://github.com/princeton-pli/hal-harness).

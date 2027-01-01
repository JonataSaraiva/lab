# lab

Applied AI studies, in Python. The roadmap is in [PLAN.md](PLAN.md); progress is tracked on a private
[board](https://claude.ai/artifact/XmLhFYsoJ6YgPCr7qYNKCK), whose code is in `board/`.

| Folder | Topic |
|---|---|
| `01-mcp` | MCP server that reads the Foundation's ADRs |
| `01-mcp/anthropic-course` | example from Anthropic's Build an MCP server course |
| `02-embeddings` | search by hand and with pgvector |
| `03-rag` | answers with citations |
| `04-evals` | 20 questions with a score, and the test attack |
| `05-observability` | tracing, cost and time per step |

Each day's folder has a `notes.md` for the "explain it in 2 minutes" exercise. A course on a topic that already has a
folder goes inside it; a new topic gets a new folder, with the next number.

## Running

```bash
uv run 01-mcp/try_server.py
```

Add a new library with `uv add <name>`, always from this folder. In VS Code, pick the Python from `.venv`.

Open the server in the MCP Inspector:

```bash
uv run mcp dev 01-mcp/hello.py
```

Connect it to Claude Code, for this project only:

```bash
claude mcp add hello -- uv run --directory ~/ownrepo/lab 01-mcp/hello.py
```

## Where to start

First, the course example, in `01-mcp/anthropic-course/server.py`:

```bash
uv run 01-mcp/try_server.py 01-mcp/anthropic-course/server.py
```

Then, the ADR server. Copy `01-mcp/hello.py` to `01-mcp/adrs.py` and replace the sum with `list_adrs` and
`read_adr(number)`. The ADRs are in `~/ownrepo/foundation/docs/adr/`, a private repository.

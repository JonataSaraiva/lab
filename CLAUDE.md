# Jhow's study lab

A study project, not a product. The roadmap is `PLAN.md`.

- Jhow writes the code for the exercises. Explain, review and help debug; give the finished solution only if he asks.
- He is a senior back-end engineer: connect each new concept to what he already knows.
- `~/ownrepo/foundation/docs/adr/` is the corpus, read-only. Nothing here writes to the Foundation.
- Keys and tokens live in `.env`, which stays out of git.
- One environment (`uv`, at the root). Add a dependency with `uv add`, when the exercise needs it.
- The MCP SDK is v2: the class is `MCPServer`, from `mcp.server`. Tutorials with `FastMCP` cover the old version.
- This repository is public and everything in it is in English. Personal notes go in `*.local.md`, which git ignores.
- Commit messages start with the topic being studied, with no issue number: `mcp: confirm the booking details in the
  book_room result`. Topics follow the folders (`mcp`, `embeddings`, `rag`, `evals`, `observability`); use `lab` for
  changes to the repository itself. In English, imperative, up to 72 characters.

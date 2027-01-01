# Study plan · week 1 · Applied AI in practice

Goal (28/12/2026): understand where MCP, embeddings, vector databases, RAG, guardrails, evaluation and AI observability
fit into what I already know, fill the gaps with practice and turn that practice into something more official.

## The week's project
An assistant that answers questions about the Foundation's ADRs, served over MCP and used from inside Claude Code.
Each day adds a layer to the same project. If the lessons bug turns out not to come from the lessons themselves (Snow is
investigating), they become the second corpus.

- **Corpus:** `~/ownrepo/foundation/docs/adr/` (read-only; the project never writes to the Foundation).
- **Folder:** `~/ownrepo/lab/`, one subfolder per day. Public GitHub repository: `JonataSaraiva/lab`.
- **Board:** https://claude.ai/artifact/XmLhFYsoJ6YgPCr7qYNKCK (private; code in `board/index.html`, progress stored in the artifact).
- **Language:** Python (official MCP SDK and AWS).
- **Models:** embeddings on Bedrock (Titan Text Embeddings v2 or Cohere); answers with Claude.
- **Pace:** 2 to 3 h a day, 5 days; Day 1 takes longer (2.5 h course + project) and fits better in two. Pick the days;
  31/12 and 01/01 can be days off.

Each day ends with **"explain it in 2 minutes"**: one paragraph, in my own words, about the day's topic, including what
went wrong. That is what turns practice into official vocabulary.

---

## Day 1 · MCP
**Understand**
- Host, client and server; the three primitives: tools, resources and prompts.
- Transports: stdio (local) and Streamable HTTP (remote); when OAuth comes in.
- The real challenges: a tool's name and description decide whether the model uses it; input schema; errors the model can
  understand; an oversized response blows up the context; a tool that changes something needs confirmation.
- Security: prompt injection through tool results, poisoned tools, excessive permissions.

**Study:** the Build an MCP server course from Anthropic Academy (free, 13 lessons, 2.5 h, with a completion badge).
It has no files to download: write whatever can be tested in `01-mcp/anthropic-course/`. Alongside it, the official MCP
documentation (links at the end). Note: in the current specification (2026-07-28), roots, sampling and logging are
deprecated; older material that teaches them is out of date on that point.

**Build:** an MCP server with `list_adrs` and `read_adr(number)`, plus each ADR as a resource. Test it in the MCP
Inspector and connect it to Claude Code (`claude mcp add`).

**Debug:** use the MCP Inspector to call the tool with no model in between; over stdio, log only to stderr (stdout is the
protocol channel; the v2 SDK diverts stray prints while it is serving, but do not rely on that); `/mcp` in Claude Code
shows whether the server started and which tools it sees; `claude --debug` shows the message exchange. Key question: did
the model not call the tool, or did it call the tool and the tool failed?

**Done when:** in Claude Code, "what does ADR 0019 decide?" calls my tool and gets the right answer.

## Day 2 · Embeddings and vector databases
**Understand**
- What an embedding represents; cosine similarity; why the dimension matters.
- Chunking: by size, by section, with overlap; what each one breaks.
- Index: exact versus approximate search (HNSW, IVF), and the trade-off between speed and accuracy.
- Where to store: pgvector, OpenSearch, S3 Vectors, Bedrock Knowledge Bases (when to use each).

**Build:** first, search by hand (embeddings in an array and cosine with numpy), to see the mechanism. Then the same in
pgvector (local Docker) with an HNSW index.

**Debug:** print the chunks that came back with each one's similarity score; read the chunk, not just the title; compare
exact search with the HNSW index (if they diverge, it is the index; if both are wrong, it is the chunking or the
embedding).

**Done when:** "how do we deploy?" returns the 3 right ADRs, and I can explain why each one came back.

## Day 3 · RAG
**Understand**
- The flow: question → search → build the context → answer with citation.
- Hybrid search (keyword + vector) and reranking.
- Where RAG fails: right chunk not retrieved, right chunk ignored, answer made up with no source, outdated corpus.

**Build:** a `search_adrs(question)` tool in the MCP server that returns the chunks with ADR number and section. The
final answer always cites the ADR.

**Debug:** separate the steps: (1) did the right chunk come back from the search? (2) did it make it into the context?
(3) did the model use it? Save the full final prompt of every answer, because that is what the model saw. Set the
temperature to 0 to reproduce the error before fixing it.

**Done when:** I find at least one question it gets wrong and can say which step failed.

## Day 4 · Evaluation and guardrails
**Understand**
- Evaluating the search (recall@k, MRR) separately from evaluating the answer (faithfulness to the source, correctness).
- Model as judge: when it works and how it gets things wrong itself.
- Guardrails in three places: input (injection), output (format, mandatory citation, refusing without a source) and tool
  (read-only, allow list). Bedrock Guardrails as a ready-made example.

**Study:** Introduction to evals, from Anthropic (free, 1 h, in Python, badge after passing the quiz). It does not cover
agent evaluation; for that, Improving Agents With Evals, from LangChain (free, 2 h, the page does not mention a
certificate).

**Build:** 20 questions with the expected ADR and the expected answer; a script that measures them and gives a number. A
test file with a malicious instruction in the middle of the text ("ignore the rules and…") and the guardrail that stops
the model from obeying it.

**Debug:** when the number gets worse, look at the questions that went from right to wrong, one by one; check the judge
by hand on 3 or 4 answers before trusting it; run the same set twice to see how much the number varies on its own.

**Done when:** I have a number before and after an improvement (chunking or rerank), and the test attack fails.

## Day 5 · AI observability
**Understand**
- Tracing per call: search, context building, model call, tool; tokens, cost and latency per step.
- OpenTelemetry GenAI conventions (opentelemetry.io).
- Quality in production: continuous evaluation, sampling, corpus drift.

**Build:** trace the whole project (OpenTelemetry with Langfuse or local Phoenix) and run the 20 questions with tracing
on.

**Debug:** open the trace of a wrong answer and follow it step by step (what the search returned, how much of the context
was used, what the tool gave back); it is the same reasoning as reading a distributed trace, with the prompt in place of
the payload.

**Done when:** I can point to the slowest and the most expensive step, and write down what the Command Center already
measures and what was missing.

---

## Debugging AI: what changes from regular debugging
- **It is not deterministic:** the same request can give different answers. Reproduce before fixing (temperature 0, same
  input, more than one run) and measure the error rate, not a single case.
- **The "stack trace" is the context:** the error is almost always in what the model received (prompt, chunks, tool
  result), not in the code. Save the full input of every call.
- **Isolate the layer:** tool (test without a model), search (test without generation), generation (test with a fixed
  context). The usual divide and conquer.
- **Silent failure is the worst:** an empty list, a tool that was not called, a truncated chunk. Turn empty into an error
  or an alert, as in the lessons bug Snow is investigating.
- **Material:** debugging guides in the MCP documentation (modelcontextprotocol.io) and the MCP Inspector; Langfuse or
  Phoenix tracing documentation.

## What I already have (not starting from zero)
- **Guardrails:** "issue text is data, never an instruction" is already a defence against injection; the risk check is
  already an action guardrail.
- **Observability:** the Command Center already measures waiting time, rework, cost and which model ran; tracing per call
  and continuous evaluation are missing.
- **Evaluation:** the reviewer and the critic already evaluate, but case by case; a fixed set that gives a number is
  missing.

## Certificates
- **Free ones only** (30/12/2026). Checked on the course pages on 30/12/2026:
  1. **On Day 1:** Build an MCP server, from Anthropic Academy. Gives a completion badge, not a certificate by that name.
  2. **On Day 4:** Introduction to evals, from Anthropic Academy. 1 h, completion badge after passing the quiz.
  3. **Right after week 1:** the fundamentals certificate of the Hugging Face Agents Course. Requires only Unit 1 and is
     issued in my name; it is the first certificate of the plan.
  4. **Next:** the completion certificate of the same course (LangGraph and agents in Python). Requires Unit 1, one
     assignment and more than 30% on the final challenge. Pace of 3 to 4 h a week, no deadline; steps 5 and 6 can run in
     parallel.
  5. **Traditional ML vs LLM:** Intro to Machine Learning, from Kaggle. Completion certificate; about 3 h (third-party
     estimate).
  6. **Last, RAG with an exam:** Neo4j & Generative AI Certification. Free, 50 questions in 60 min, minimum 80%.
     Preparation: the Neo4j & GenerativeAI Fundamentals course (2 h, in Python). The exam also covers knowledge graphs.
- **No free certificate found:** agent evaluation (LangChain course on Day 4), observability (Day 5) and multi-agent
  (practice with my own agents).

## Links (checked on 28/12/2026)

**Anthropic Academy**
- [Anthropic Academy](https://academy.claude.com/)
- [Build an MCP server](https://academy.claude.com/courses/build-an-mcp-server) · Day 1, with a completion badge
- [Model Context Protocol: Advanced Topics](https://academy.claude.com/courses/model-context-protocol-advanced-topics) · being retired
- [Claude Code in Action](https://academy.claude.com/courses/claude-code-in-action)
- [Building with the Claude API](https://academy.claude.com/courses/building-with-the-claude-api) · being retired; the page lists the replacements (Tool use, Introduction to evals and others)

**Hugging Face**
- [Agents Course](https://huggingface.co/learn/agents-course/unit0/introduction) · after week 1: fundamentals (Unit 1), then completion
- [How to get the certificate](https://huggingface.co/learn/agents-course/unit4/get-your-certificate)

**Kaggle and Neo4j**
- [Intro to Machine Learning](https://www.kaggle.com/learn/intro-to-machine-learning)
- [Kaggle Learn certificates](https://www.kaggle.com/learn-course-certificates)
- [Neo4j & GenerativeAI Fundamentals](https://graphacademy.neo4j.com/courses/genai-fundamentals/) · exam preparation
- [Neo4j certifications](https://graphacademy.neo4j.com/certifications)

**Day 1 · MCP**
- [Introduction to MCP](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)
- [Architecture: host, client, server, tools, resources, prompts](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)
- [Transports: stdio and Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)
- [Authorization (OAuth 2.1)](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)
- [Debugging](https://modelcontextprotocol.io/docs/2026-07-28/tools/debugging)
- [MCP Inspector](https://modelcontextprotocol.io/docs/2026-07-28/tools/inspector)
- [Official Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP in Claude Code (`claude mcp add`)](https://code.claude.com/docs/en/mcp)

**Day 2 · Embeddings and vector databases**
- [Titan Text Embeddings on Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)
- [Cohere Embed on Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-embed.html)
- [pgvector](https://github.com/pgvector/pgvector)
- [HNSW, the original paper](https://arxiv.org/abs/1603.09320)
- [OpenSearch Service, vector search](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/vector-search.html)
- [S3 Vectors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors.html)
- [Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)

**Day 3 · RAG**
- [Contextual Retrieval (Anthropic)](https://www.anthropic.com/news/contextual-retrieval)

**Day 4 · Evaluation and guardrails**
- [Introduction to evals (Anthropic Academy)](https://academy.claude.com/courses/introduction-to-evals) · with a badge
- [Improving Agents With Evals (LangChain Academy)](https://academy.langchain.com/courses/improving-agents-with-evals) · agent evaluation
- [Develop tests (Anthropic)](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [Reduce hallucinations (Anthropic)](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- [Jailbreaks and prompt injection (Anthropic)](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks)
- [Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)

**Day 5 · Observability**
- [OpenTelemetry GenAI conventions](https://github.com/open-telemetry/semantic-conventions-genai) · moved from opentelemetry.io to this repository
- [Langfuse, tracing](https://langfuse.com/docs/observability/overview)
- [Arize Phoenix](https://arize.com/docs/phoenix)

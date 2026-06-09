# Autonomous Legal Intelligence Agent — Architecture Reference

## Big Picture

This system is a production-grade, multi-agent legal intelligence platform. Its job is to automatically analyze any legal contract, identify every risky clause, classify severity, compare against standard templates, and produce a structured risk report with redline suggestions. It also continuously monitors regulatory sources and maps new regulations to affected contracts in the library.

The entire platform is exposed as four MCP (Model Context Protocol) servers, which means any developer can connect it to Claude Desktop as native capabilities — no API integration code required.

---

## Complete System Architecture (ASCII)

```
                         ┌─────────────────────────────────────────────────┐
                         │              USER INTERFACES                     │
                         │                                                  │
                         │  Streamlit UI (Port 8501)   Claude Desktop MCP  │
                         │  ─────────────────────────  ─────────────────── │
                         │  design.py (zero-setup demo) contract_intel_mcp │
                         │  frontend/app.py (full UI)  regulatory_intel_mcp│
                         │                             document_search_mcp  │
                         │                             risk_evaluation_mcp  │
                         └────────────────┬────────────────────────────────┘
                                          │ HTTP REST / MCP stdio
                         ┌────────────────▼────────────────────────────────┐
                         │         FastAPI Backend (Port 8000)              │
                         │         backend/api/main.py                     │
                         │                                                  │
                         │  /api/contracts/upload    POST                  │
                         │  /api/contracts/review    POST                  │
                         │  /api/contracts/search    POST                  │
                         │  /api/regulatory/check    POST                  │
                         │  /api/evaluation/run      POST                  │
                         │  /api/redteam/run         POST                  │
                         │  /api/dashboard/stats     GET                   │
                         └────────────────┬────────────────────────────────┘
                                          │
             ┌────────────────────────────┼────────────────────────────┐
             │                            │                            │
    ┌────────▼────────┐        ┌──────────▼──────────┐     ┌──────────▼──────────┐
    │ Document Service│        │ AutoGen 4-Agent      │     │ Regulatory Agent    │
    │                 │        │ Review Pipeline      │     │                     │
    │ PDF text extract│        │                      │     │ URL fetch + hash    │
    │ Claude Vision   │        │ 1. Extractor         │     │ change detection    │
    │ GPT-4o fallback │        │   (Claude Sonnet)    │     │ impact mapping      │
    │ Chunk + embed   │        │ 2. Risk Analyst      │     │ APScheduler cron    │
    │ Milvus upsert   │        │   (GPT-4o)           │     └─────────────────────┘
    └─────────────────┘        │ 3. Comparator        │
                               │   (Gemini Pro)       │
                               │ 4. Synthesis         │
                               │   (Claude Opus)      │
                               └──────────────────────┘
                                          │
             ┌────────────────────────────┼────────────────────────────┐
             │                            │                            │
    ┌────────▼────────┐        ┌──────────▼──────────┐     ┌──────────▼──────────┐
    │ Milvus / Zilliz │        │ PostgreSQL (Neon)    │     │ Langfuse (Cloud)    │
    │ Cloud (Vector)  │        │                      │     │                     │
    │                 │        │ contracts            │     │ Every LLM call      │
    │ legal_contracts │        │ extracted_clauses    │     │ traced with tokens  │
    │ regulatory_docs │        │ contract_reviews     │     │ cost, latency       │
    │ semantic_cache  │        │ regulatory_documents │     │ model version       │
    └─────────────────┘        │ regulatory_impacts   │     └─────────────────────┘
                               │ governance_records   │
                               │ evaluation_runs      │
                               │ red_team_runs        │
                               └──────────────────────┘
```

---

## Main Pipeline — Every Step Numbered

### Pipeline 1: Contract Upload and Indexing

```
User uploads PDF
      │
      ▼
[1] FastAPI receives file → saves to temp path
      │
      ▼
[2] Unstructured library extracts text chunks
    Strategy: hi_res, infer_table_structure=True
    Fallback: pypdf if unstructured fails
      │
      ▼
[3] For each page (up to 20):
    → pdf2image converts page to JPEG
    → Claude Vision analyzes image
    → Extracts: tables, signatures, stamps, handwritten notes, redlines
    → GPT-4o Vision as automatic fallback if Claude fails
      │
      ▼
[4] Text chunks + Vision outputs merged per page
    Vision content appended to relevant chunks
    Flag: has_vision_enrichment=True for enriched chunks
      │
      ▼
[5] OpenAI text-embedding-3-small called for all chunks
    Batched in groups of 100 to stay under API limits
      │
      ▼
[6] Each chunk stored in Milvus (Zilliz Cloud)
    Collection: legal_contracts
    Fields: id, embedding, contract_id, chunk_index, page_number,
            text, has_vision_enrichment, clause_type, document_type
      │
      ▼
[7] Contract metadata stored in PostgreSQL (Neon)
    Table: contracts
    Status updated to "ready"
      │
      ▼
[8] Return: contract_id, total_chunks, pages_with_vision
```

### Pipeline 2: Contract Review (4-Agent)

```
Contract ID received
      │
      ▼
[1] Retrieve full contract text from Milvus
    Search with dummy embedding + contract_id filter
    Sort chunks by chunk_index
    Concatenate to full text
      │
      ▼
[2] Agent 1 — Extractor (Claude Sonnet 3.5)
    Input: full contract text
    Task: find and list every clause by type
    Output JSON: {clauses: [{clause_type, clause_text, page_indicator}]}
      │
      ▼
[3] Agent 2 — Risk Analyst (GPT-4o)
    Input: extracted clauses + risk pattern library (47 patterns)
    Task: classify risk level for each clause with reasoning
    Output JSON: {risk_assessments: [{risk_level, risk_reasoning, patterns_matched}]}
      │
      ▼
[4] Agent 3 — Comparator (Gemini 1.5 Pro)
    Input: clauses + standard template for contract type
    Task: flag every deviation from standard
    Output JSON: {deviations: [{clause_type, deviation, standard_says, contract_says, severity}]}
      │
      ▼
[5] Agent 4 — Synthesis (Claude Opus)
    Input: all three agent outputs
    Task: produce final risk report
    Output JSON: {overall_risk_score, overall_risk_level, executive_summary,
                  top_5_issues, negotiation_priorities, deal_breakers,
                  acceptable_as_is, confidence_score}
      │
      ▼
[6] Store review in PostgreSQL: contract_reviews table
    Store individual clauses: extracted_clauses table
      │
      ▼
[7] Return full review result to caller
    Langfuse traces every agent call with tokens + cost
```

### Pipeline 3: Semantic Search

```
User query received
      │
      ▼
[1] Groq Llama3 rewrites query for legal search
    "which contracts let them use our data" →
    "vendor data rights AI training license clauses"
      │
      ▼
[2] Check semantic cache in Milvus (cache collection)
    If similar query found with score >= 0.92 → return cached result
    Cost: $0
      │
      ▼
[3] Cache miss: embed rewritten query with OpenAI
      │
      ▼
[4] Search Milvus legal_contracts collection
    COSINE similarity, top_k * 2 candidates
    Optional: filter by contract_id
      │
      ▼
[5] Cohere rerank-v3.0 reranks results
    Returns top_k most relevant
      │
      ▼
[6] Store query+result in semantic cache for future
      │
      ▼
[7] Return: results with text, contract_id, page_number, relevance_score
```

### Pipeline 4: Regulatory Monitoring

```
APScheduler triggers every 24 hours (or manual trigger)
      │
      ▼
[1] For each URL in REGULATORY_SOURCES:
    → Fetch URL with aiohttp
    → Compute SHA-256 hash of content
      │
      ▼
[2] Compare hash to last stored hash in PostgreSQL
    If same → log "no change" → skip
    If different or first time → process as new document
      │
      ▼
[3] Process regulatory document:
    → Extract text (same pipeline as contracts)
    → Embed chunks
    → Store in Milvus regulatory_documents collection
    → Store metadata in regulatory_documents table
      │
      ▼
[4] Generate change summary using Groq (fast, cheap)
      │
      ▼
[5] Map change to affected contracts:
    → Embed change summary
    → Search contract library for similar content
    → For each matching contract: generate impact assessment
    → Store in regulatory_impacts table
      │
      ▼
[6] Return: sources_checked, changes_detected, contracts_impacted
```

---

## Storage — What Goes Where and Why

### Milvus / Zilliz Cloud (Vector Database)
Three collections:

**legal_contracts** — Every contract chunk as a vector embedding. This enables semantic search: finding relevant clauses without exact keyword matches. Stored here because vector similarity search at scale requires a dedicated vector database. Milvus supports filtering by contract_id so you can restrict search to one contract.

**regulatory_documents** — Every chunk from every regulatory source as vectors. Enables semantic matching between new regulations and existing contract clauses.

**semantic_cache** — Embeddings of past queries with their responses. Any future query with cosine similarity >= 0.92 returns cached response instantly. Saves API costs when legal teams ask similar questions repeatedly.

### PostgreSQL / Neon (Relational Database)
Structured business data that needs ACID guarantees, foreign keys, and complex queries:

**contracts** — File metadata, processing status, chunk counts. Primary record for every contract in the system.

**extracted_clauses** — Individual clauses found by the Extractor agent. Normalized for querying — "show me all critical liability_cap clauses across all contracts."

**contract_reviews** — Full agent output stored as JSONB. Enables review history, re-querying results without re-running agents, and cost tracking.

**regulatory_documents** — Hash + metadata for every monitored regulatory source. Hash enables change detection without re-downloading entire documents.

**regulatory_impacts** — Which regulation affects which contract. Join table enabling "show all contracts affected by SEBI circular X."

**governance_records** — Audit trail of human decisions (approved/rejected/escalated). Required for regulated industries.

**evaluation_runs** — Custom LLM judge scores over time. Enables tracking system quality improvement.

**red_team_runs** — Adversarial test results per iteration. Shows before/after failure rate improvement.

---

## All Frontend Pages

### design.py (Standalone Demo — No Setup Required)

**Dashboard** — Overview metrics, 30-day activity chart, risk distribution pie, recent reviews, regulatory alerts, system intelligence summary. Designed for a hiring manager or investor to understand the system at a glance.

**Contract Upload & Review** — Simulates uploading a file, shows the processing pipeline with a progress bar, then displays a full review report with risk score, executive summary, top 5 issues with redlines, deal breakers, and the live agent conversation trace. Shows vision processing results.

**Agent Conversation** — Shows the 4-agent conversation in real time with animated typing. Demonstrates that multiple AI providers collaborate in a conversation, not just a single API call.

**Contract Search** — Semantic search demo showing query rewriting, cache check, Milvus results, and Cohere reranking. Demonstrates the query rewriting showing before/after.

**Regulatory Monitor** — Shows 6 monitored regulatory sources, recent changes from SEBI/GDPR/RBI, with expandable impact reports per change.

**Evaluation & Benchmark** — Shows the 4-dimension custom judge scores with bar chart, history of evaluation runs, before/after improvement trend.

**Red-Teaming Suite** — Shows before/after failure rates by attack category, adversarial contract table, patches applied, iteration progress chart.

**MCP Server Demo** — Shows all 4 MCP servers and their tools, simulates a Claude Desktop conversation using the tools, shows connection config JSON.

**Cost & FinOps** — Cost by model pie chart, daily spend trend, per-query cost table, cache savings calculation, optimization insights.

### frontend/app.py (Full App — Requires Backend)

Same pages but all data is live from the FastAPI backend. File upload works. Real API calls made. Reviews run against real AI models. Requires .env configured.

---

## Observability and Monitoring

### Langfuse Cloud (Primary)
Every LLM call is automatically traced. For each call stored:
- Prompt (full text)
- Response (full text)
- Model name and version
- Token count (input + output)
- Cost in USD
- Latency in milliseconds
- Parent trace ID (links all 4 agent calls for one review into one trace)

This means for any contract review, you can open Langfuse and see the exact conversation with each of the 4 agents, what they produced, how long each took, and what it cost.

### FastAPI Structured Logging (structlog)
Every request logs: method, path, status code, duration, contract_id if applicable. JSON formatted so it can be ingested by any log aggregator.

### Monitoring Dashboard (docs/monitoring-dashboard.json)
Grafana-compatible dashboard with panels for:
- Review latency percentiles (p50, p95, p99)
- Cost per model over time
- Cache hit rate trend
- Regulatory check status
- Error rate by endpoint
- Contract upload success/failure rate

---

## Technology Choices with Reasoning

**AutoGen 0.2** — Multi-agent conversation orchestration. Chosen over LangGraph because it supports true agent-to-agent communication where agents can challenge each other's outputs. This is the first project using AutoGen — LangChain/LangGraph were used in all prior projects.

**Milvus via Zilliz Cloud** — Vector database for embeddings. Chosen because it was the only major vector database not previously used (Pinecone, Qdrant, LanceDB, Weaviate all used in prior projects). Zilliz Cloud provides managed Milvus with a free tier — no Docker required for demos.

**Claude Vision + GPT-4o Vision** — Multi-modal document processing. Claude is primary because it handles legal document layout well. GPT-4o is automatic fallback if Claude Vision fails. This is the first multi-modal work in this engineer's portfolio.

**MCP (Model Context Protocol)** — Tool protocol for Claude Desktop integration. Chosen because it is the emerging standard for AI agent capabilities. All 4 servers expose real business intelligence as native Claude capabilities. First MCP-primary project.

**PostgreSQL / Neon** — Relational storage. Chosen over pure NoSQL because contract review data has complex relationships (contracts→reviews→clauses, regulations→impacts→contracts) that benefit from JOIN queries and foreign key constraints. Neon provides serverless PostgreSQL with free tier.

**OpenAI text-embedding-3-small** — Embedding model. Chosen for 1536-dimensional vectors at low cost ($0.02/million tokens). Compatible with Milvus's COSINE metric type.

**Cohere rerank-v3.0** — Reranking. Separating retrieval (Milvus ANN search) from reranking (Cohere cross-encoder) improves relevance because ANN search optimizes for speed not precision.

**Groq + Llama3-8b** — Used for cheap, fast operations: query rewriting, change summaries, impact descriptions. At 500 tokens/second, Groq handles high-volume classification without using expensive frontier models.

**Langfuse Cloud** — LLM observability. Chosen over LangSmith because it has a generous free tier and stores full prompts/responses, not just metadata.

**FastAPI** — REST API framework. Async-first, Pydantic-native, automatic OpenAPI docs at /docs.

**Alembic** — Database migrations. Version-controlled schema changes, works with SQLAlchemy.

**APScheduler** — In-process task scheduling for regulatory monitoring. Simpler than Celery for a single-service deployment.

---

## Deployment Options

### Option 1: Render (Cloud — Recommended for Demo)
1. Push to GitHub
2. Create Web Service on render.com pointing at repository
3. Set all environment variables from .env.example
4. render.yaml is pre-configured: free PostgreSQL + free web service
5. FastAPI auto-deploys on every push
6. Streamlit deployed separately on share.streamlit.io

### Option 2: Docker Compose (Local Development)
1. Copy .env.example to .env and fill in API keys
2. docker-compose up
3. Backend on :8000, Streamlit on :8501, PostgreSQL on :5432
4. Note: Milvus still uses Zilliz Cloud (not local Docker) as decided in project planning

### Option 3: Manual Local
1. pip install -r requirements.txt
2. Configure .env
3. alembic upgrade head
4. uvicorn backend.api.main:app --reload
5. streamlit run frontend/app.py

### Demo Only (Zero Setup)
streamlit run design.py
pip install streamlit plotly pandas
No API keys, no database, no backend required.

---

## Cost and Business Value

### AI API Costs
Per contract review: $0.007–$0.015 depending on contract length and model routing.
Monthly estimate for 200 reviews: $1.40–$3.00.
Total project cost over 3 months of testing: 1,500–2,500 INR.

### Cache Economics
Semantic cache hits rate approximately 30–40% in typical legal team usage because legal teams ask similar questions about similar contract types repeatedly. Each cache hit saves one full embedding + search call.

### Business Value Framing
A junior lawyer in India costs ₹60,000/month. Each contract review takes 2–4 hours. At ₹400/hour that is ₹800–1,600 per contract review. This system does the same review in 47 seconds for ₹1.20. For a company processing 100 contracts per month, that is ₹80,000–160,000 per month in labor cost replaced. Harvey AI ($3B valuation) is solving exactly this problem at scale.

---

## How MCP Integration Works

The Model Context Protocol is a standard developed by Anthropic that lets any application expose capabilities as tools that Claude can call natively. This project implements MCP servers, not MCP clients.

When you add the legal-contract-intelligence server to Claude Desktop's config file, Claude can automatically call review_contract, extract_clauses, flag_risky_clauses, compare_to_template, generate_redline_suggestions, and get_negotiation_priorities without the user doing anything special.

A user says: "Review this contract and tell me if I should sign it" and pastes contract text. Claude automatically decides to call review_contract, gets the structured result, and formats a natural language response. No special prompting required by the user.

This is the key differentiator of this project versus all other contract review tools: it integrates into where lawyers and business teams already work rather than requiring them to use a separate application.

---

## Datadog Observability — Complete Setup

### Why Datadog in This Project

Most GenAI portfolio projects use only free tools — Langfuse, print logs. Datadog is what every production legal tech company actually runs. Adding it signals production thinking and separates this project from everything else at the portfolio level.

Datadog covers four things simultaneously that would otherwise require four separate tools: application performance monitoring (APM), AI/LLM observability, custom business metrics, and log management. All correlated to the same trace ID.

### What Is Instrumented

**APM — ddtrace-run launcher**

The Dockerfile and render.yaml start the app with `ddtrace-run uvicorn backend.api.main:app` instead of plain uvicorn. This single change instruments everything automatically:

- Every FastAPI HTTP request becomes a trace with endpoint, method, status code, duration
- Every SQLAlchemy query (INSERT, SELECT) appears as a child span in that trace
- Every httpx/requests call to Anthropic, OpenAI, Google appears as a child span
- CPU, memory, thread counts streamed as runtime metrics

No code changes required for this layer.

**LLM Observability — LLMSpan context manager**

`backend/core/datadog_setup.py` defines the LLMSpan class. It wraps each agent call with a Datadog span tagged with model, provider, agent role. On exit it records tokens, cost, and error status. The four agent calls for one contract review appear as four child spans under the parent HTTP trace — you can see the flame graph showing exactly how 47 seconds breaks down across Extractor → Risk Analyst → Comparator → Synthesis.

**Custom Metrics — DogStatsD via backend/core/metrics.py**

All 40+ custom metrics are defined in one file. Every function in metrics.py emits via the statsd singleton from datadog_setup.py. If the Datadog agent is unavailable, the _NoOpStatsd class silently absorbs all calls — the app continues to function without observability rather than crashing.

**Log correlation — backend/core/logging.py**

The _add_datadog_trace_context structlog processor injects dd.trace_id and dd.span_id into every JSON log line when a Datadog APM span is active. This creates the link: you see an error log in Datadog Logs, click the trace ID, and jump directly to the full APM flame graph for that specific contract review.

### Architecture With Datadog

```
┌─────────────────────────────────────────────────┐
│         FastAPI Backend (ddtrace-run)            │
│                                                  │
│  HTTP request → APM span created automatically  │
│       │                                          │
│  ┌────▼──────────────────────────────────┐       │
│  │ 4-Agent Pipeline                      │       │
│  │  LLMSpan(extractor)   → child span    │       │
│  │  LLMSpan(risk_analyst) → child span   │       │
│  │  LLMSpan(comparator)  → child span    │       │
│  │  LLMSpan(synthesis)   → child span    │       │
│  └────────────────────────────────────┬──┘       │
│                                       │          │
│  metrics.review_completed(...)  ──────┤          │
│  metrics.agent_call(...)        ──────┤          │
│  logger.info("Review done",...) ──────┘          │
│    (dd.trace_id injected automatically)          │
└──────────┬──────────────────────────────────────┘
           │
    ┌──────▼──────┐
    │  Datadog    │  ← port 8126 (APM traces)
    │  Agent      │  ← port 8125 (DogStatsD metrics)
    │  Container  │  ← stdout logs (container log collection)
    └──────┬──────┘
           │ HTTPS
    ┌──────▼──────┐
    │  Datadog    │  APM Service Map
    │  Cloud      │  LLM Observability dashboard
    │  Platform   │  Custom Metrics dashboards
    │             │  Log Explorer (searchable, correlated)
    └─────────────┘
```

### Datadog Dashboard

`docs/datadog-dashboard.json` is a complete Datadog dashboard definition with 8 widget groups and 25+ panels. Import it: Datadog → Dashboards → New Dashboard → Import JSON. Template variables $env and $service let you filter between development and production.

Key panels:
- Business Overview: total reviews, total cost, cache hit rate, judge score, red-team failure rate
- APM Request Performance: latency p50/p95/p99, error rates, throughput
- LLM Observability: per-agent latency, token usage, cost per hour by model, error rates
- Milvus Vector DB: search latency, cache hit vs miss rate
- Quality Gates: judge 4-dimension scores over time, red-team failure rate by iteration and category
- Regulatory Monitoring: changes detected by source, contracts impacted per check
- FinOps: daily cost by feature, cache savings vs actual spend
- Risk Distribution: reviews by risk level, vision pages analyzed

### Alerts Configured

Six monitors should be set up in Datadog after importing the dashboard:

Review latency p95 > 90 seconds triggers PagerDuty — the review SLA is 90 seconds.

LLM judge overall score falls below 80% triggers Slack #legal-ai-alerts — this means system quality degraded, investigate agent prompt changes.

Red-team failure rate exceeds 15% on any iteration triggers email — a patch regression.

API error rate exceeds 0.5% over 5 minutes triggers Slack — something wrong with the backend.

Daily AI cost exceeds $5 triggers Slack #finops — budget alert.

Semantic cache hit rate falls below 20% over 24 hours triggers email — cache may need warming or threshold adjustment.

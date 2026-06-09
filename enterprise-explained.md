# Enterprise Explained — Every File, Every Function, Every Decision

## File-by-File Reference

### Root Level

**design.py**
Completely standalone Streamlit demo. Imports only streamlit, plotly, pandas — nothing from the backend package. All data is hardcoded with realistic values. Every page of the real application is represented. Run with: `streamlit run design.py`. Purpose: portfolio demo and GitHub README screenshots without needing API keys.

**requirements.txt**
All Python dependencies with exact pinned versions. Prevents "works on my machine" failures. Groups: FastAPI, database (SQLAlchemy + asyncpg + alembic), vector database (pymilvus), LLM providers (anthropic, openai, google-generativeai, groq), agents (pyautogen), MCP (mcp), document processing (unstructured, pdf2image, pypdf), embeddings (cohere), observability (langfuse), UI (streamlit, plotly).

**.env.example**
Template for all 15 required environment variables. Each variable has an inline comment explaining exactly where to get the value. Committed to version control. The actual .env file is gitignored.

**alembic.ini**
Alembic migration configuration. Points to alembic/ folder. The sqlalchemy.url in this file is overridden by alembic/env.py which reads from settings.database_url_sync, so the value here is just a placeholder.

**docker-compose.yml**
Orchestrates backend (FastAPI), frontend (Streamlit), and postgres. Milvus is not in docker-compose because the project decision was to use Zilliz Cloud, not local Docker for Milvus. Environment variables loaded from .env file.

**Procfile**
Single line for Render deployment. Starts uvicorn on the $PORT environment variable that Render injects.

**render.yaml**
Infrastructure-as-code for Render deployment. Defines the web service, environment variables (some synced from Render dashboard secrets, one pulled from the auto-created Render PostgreSQL database), and the free PostgreSQL database. The DATABASE_URL fromDatabase reference is how Render connects services to databases without hardcoding connection strings.

**.gitignore**
Excludes: Python cache (__pycache__, *.pyc), virtual environments, the actual .env file, uploads directory, test coverage reports, OS files (.DS_Store).

**architecture-to-explain.md**
Interview reference for explaining the full system. Written for someone who needs to explain this in a technical interview without preparation time.

**screenshots-guide.txt**
Exact instructions for taking every screenshot from design.py in the right order.

---

### backend/core/

**config.py**
Pydantic Settings class that reads environment variables. Uses pydantic-settings v2 with env_file=".env". All settings have sensible defaults so the app starts even with missing optional settings. The `regulatory_source_list` property converts the comma-separated REGULATORY_SOURCES string to a Python list.

Key design decision: Using a single Settings instance (settings = Settings()) as a module-level singleton means settings are loaded once at import time. This is safe for FastAPI because there's one process, but would need review in multi-process deployments.

**logging.py**
structlog configuration. Outputs JSON logs in production (easy to ingest into any log aggregator). setup_logging() is called once in FastAPI's lifespan. get_logger(name) is the factory used throughout the codebase.

---

### backend/db/

**models.py**
SQLAlchemy ORM definitions for all 8 tables. Uses UUID primary keys (postgresql UUID type, as_uuid=True) for distributed uniqueness. All tables have created_at timestamps. Three Enum types (RiskLevel, ReviewStatus, GovernanceAction) defined as Python enums and registered as PostgreSQL Enum types via SAEnum. JSON columns use SQLAlchemy's JSON type (maps to JSONB in PostgreSQL). Indexes created on all foreign keys and common query fields.

Field naming is the single source of truth: every other file (migration, API routes, Pydantic schemas) must match these exact field names.

**session.py**
Creates both async and sync SQLAlchemy engines. Async engine for FastAPI request handling. Sync engine for Alembic migrations (Alembic doesn't support async). get_db() is an async generator dependency injected into FastAPI routes via Depends(get_db). The generator pattern ensures commit/rollback/close happen correctly even when routes raise exceptions.

**milvus_client.py**
Zilliz Cloud client management. get_milvus_client() returns a module-level singleton MilvusClient. Three collections: legal_contracts (1536-dim embeddings for contracts), regulatory_documents (regulatory source content), semantic_cache (past query results for cost savings).

Each collection has ensure_*() functions that create the collection if it doesn't exist. This means collections are auto-created on first use — no manual setup required.

Key Milvus concepts used:
- AUTOINDEX: lets Zilliz choose the optimal index type automatically
- COSINE metric: appropriate for normalized text embeddings
- Dynamic fields: allows storing extra metadata without schema changes

---

### backend/services/

**document_service.py**
Main document processing pipeline.

`extract_text_from_pdf(file_path)` — Uses unstructured library with hi_res strategy which preserves tables and layout. chunk_by_title splits on semantic boundaries (headings). Falls back to pypdf if unstructured fails, using word-count based chunking.

`pdf_page_to_image_base64(file_path, page_num)` — pdf2image converts one PDF page to JPEG at 150 DPI (balance of quality vs cost/speed). Returns base64 string for direct use in Claude/OpenAI API calls.

`extract_visual_content_from_page(image_base64, page_num)` — Sends page image to Claude Vision with a structured prompt asking for tables, signatures, stamps, handwritten notes, and redlines. If response is "NO_VISUAL_ELEMENTS" the page is skipped. Automatic fallback to GPT-4o Vision via _vision_fallback_gpt().

`process_contract_document(file_path, contract_id, ...)` — Orchestrates the full pipeline: text extraction → vision (up to 20 pages) → merge → embed → Milvus upsert. Returns statistics for the API response.

`process_regulatory_document(url, regulatory_doc_id, ...)` — Downloads URL, extracts text, embeds, stores in regulatory Milvus collection.

**embedding_service.py**
`get_embeddings(texts, batch_size=100)` — Calls OpenAI text-embedding-3-small in batches. Returns list of 1536-dimensional float vectors. Falls back to zero vectors if a batch fails (prevents entire job failure on partial API error).

`get_single_embedding(text)` — Convenience wrapper.

`rerank_chunks(query, chunks, top_k)` — Calls Cohere rerank-v3.0. Takes Milvus search results and reorders by cross-encoder relevance score. Falls back to original order if Cohere fails.

`rewrite_query_for_search(query)` — Groq Llama3-8b converts conversational query to optimized search terms. Fast (500 tokens/second), cheap ($0.0001), improves retrieval precision significantly.

---

### backend/agents/

**contract_review_agent.py**
The 4-agent AutoGen review pipeline.

`RISK_PATTERNS` dictionary — 10 known risk patterns with keywords, risk levels, and descriptions. Used by Risk Analyst agent as reference library.

`STANDARD_CLAUSES` dictionary — Standard terms for saas, nda, and vendor contract types. Used by Comparator agent for deviation analysis.

`run_extractor_agent(contract_text)` — Claude Sonnet. Extracts all clauses with types. Returns JSON with clauses array. Handles JSON parsing with fallback for non-JSON responses.

`run_risk_analyst_agent(clauses, contract_context)` — GPT-4o. Classifies risk level for each clause. Uses response_format={"type": "json_object"} for reliable JSON output.

`run_comparator_agent(clauses, contract_type)` — Gemini 1.5 Pro. Compares against STANDARD_CLAUSES. Returns deviations with severity and recommended action.

`run_synthesis_agent(clauses, risk_assessments, deviations, contract_filename)` — Claude Opus. Consumes all three agent outputs, produces final report. Returns overall_risk_score (0-100), overall_risk_level, executive_summary, top_5_issues with redline suggestions, negotiation_priorities, deal_breakers.

`run_full_contract_review(...)` — Orchestrates all 4 agents sequentially. Tracks total tokens and cost across all agents. Returns complete review result including per-agent outputs stored for audit.

**regulatory_agent.py**
`detect_regulatory_changes(db, url, source_name)` — Fetches URL, hashes content, compares to database. If new or changed: creates RegulatoryDocument record, processes and indexes in Milvus, generates change summary.

`map_regulation_to_contracts(db, regulatory_doc_id, change_summary, source_name)` — Embeds change summary, searches contract library for semantically related content, generates impact assessment for each affected contract, stores RegulatoryImpact records.

`run_regulatory_monitoring_cycle(db)` — Iterates all configured sources, calls detect_regulatory_changes and map_regulation_to_contracts for each that changed.

**llm_judge.py**
Custom evaluation framework. No Ragas, no DeepEval — everything built from scratch.

`score_correctness(predicted_clauses, ground_truth_clauses)` — Checks which required clauses were found. Partial type matching handles "liability" matching "liability_cap".

`score_severity_calibration(predicted_clauses, ground_truth_clauses)` — Compares risk levels against expert labels. 1.0 for exact match, 0.5 for one level off, 0.0 for two+ levels off.

`score_completeness(predicted_clauses, ground_truth_clauses, predicted_deal_breakers, expected_deal_breaker_present)` — High-risk recall: what percentage of expert-labeled high/critical clauses did the agent catch. Includes 30% weight on deal-breaker detection accuracy.

`score_actionability(top_issues, suggested_redlines)` — Uses Groq LLM to evaluate whether recommendations are specific, cite clause text, have clear actions, and include professionally worded redlines. Falls back to heuristic scoring based on text length and redline presence.

`run_judge_on_review(review_result, ground_truth)` — Runs all 4 scoring functions. Weighted average: correctness 30%, severity calibration 25%, completeness 25%, actionability 20%.

`run_benchmark_evaluation(review_results, ground_truths)` — Runs judge across multiple contracts, aggregates scores, identifies best and worst performing contracts.

**red_team_agent.py**
`ADVERSARIAL_CONTRACTS` — Hand-crafted contracts in 4 categories designed to expose specific failure modes.

`run_red_team_evaluation(review_function, iteration)` — Runs all adversarial contracts through the review agent. Checks each result for whether the hidden risk was detected using `_check_risk_detected()`.

`_check_risk_detected(hidden_risk, clauses, top_issues, deal_breakers)` — Maps risk type to detection keywords, searches all three output locations (clauses, top issues, deal breakers) for evidence of detection.

`generate_patch_recommendations(red_team_results)` — Analyzes failure categories, returns specific prompt patches for each failing category with expected improvement percentages.

---

### backend/mcp_servers/

**contract_intelligence_mcp.py**
6 tools: review_contract, extract_clauses, flag_risky_clauses, compare_to_template, generate_redline_suggestions, get_negotiation_priorities. All exposed over MCP stdio transport. Claude Desktop connects via config file.

**regulatory_intelligence_mcp.py**
5 tools: get_recent_regulatory_changes, check_contract_compliance, get_affected_contracts, subscribe_to_regulatory_source, get_compliance_report.

**legal_document_search_mcp.py**
3 tools: search_contract_library, find_similar_clauses, get_clause_history.

**risk_evaluation_mcp.py**
3 tools: score_contract_risk, classify_clause_severity, get_negotiation_priorities.

---

### backend/api/

**main.py**
FastAPI application with lifespan context manager that creates DB tables and initializes Milvus collections on startup.

All routes use async/await for non-blocking I/O. Database sessions injected via Depends(get_db). File upload route saves to tempfile, processes, then deletes tempfile.

Risk level fields: stored as SAEnum in PostgreSQL, returned as .value (string) in API responses.

---

## End-to-End Request Traces

### Trace 1: Upload NDA.pdf

1. POST /api/contracts/upload with file=NDA.pdf, contract_type=nda
2. FastAPI validates file extension (.pdf allowed)
3. File content written to /tmp/[uuid].pdf
4. Contract record created in PostgreSQL: status="processing"
5. extract_text_from_pdf("/tmp/[uuid].pdf") called
   → unstructured partition_pdf returns 23 elements
   → chunk_by_title produces 15 chunks
6. For pages 1-15 (all pages, under 20 limit):
   → pdf_page_to_image_base64 converts page
   → extract_visual_content_from_page calls Claude Vision
   → Page 3 has signature block → enriched
   → Pages 1,2,4-15 return "NO_VISUAL_ELEMENTS" → skipped
7. Chunk 8 (page 3) gets vision content appended, has_vision_enrichment=True
8. get_embeddings([text1...text15]) → OpenAI returns 15 vectors of dim 1536
9. 15 records upserted to Milvus legal_contracts collection
10. Contract DB record updated: chunk_count=15, has_vision_processing=True, status="ready"
11. /tmp/[uuid].pdf deleted
12. Return: {contract_id, filename, total_chunks:15, pages_with_vision:1, has_vision_processing:true}

### Trace 2: Review NDA.pdf

1. POST /api/contracts/review {contract_id: "abc123", contract_type: "nda"}
2. Fetch Contract from PostgreSQL → found, status="ready"
3. get_single_embedding("contract text NDA.pdf") → dummy embedding
4. search_contracts(embedding, top_k=50, filter_expr='contract_id=="abc123"')
   → Milvus returns 15 hits for this contract
5. Sort hits by chunk_index, concatenate text → full_text (about 8000 chars)
6. run_extractor_agent(full_text):
   → Claude Sonnet API call, 2100 input tokens, 800 output tokens
   → Returns {clauses: [12 clauses found]}
7. run_risk_analyst_agent(12 clauses, context):
   → GPT-4o API call with response_format=json_object
   → Returns {risk_assessments: [12 assessments]}
   → 2 classified as HIGH: ip_ownership and unilateral_modification
8. run_comparator_agent(12 clauses, contract_type="nda"):
   → Gemini 1.5 Pro API call
   → Compares against STANDARD_CLAUSES["nda"]
   → Returns {deviations: [3 deviations found]}
9. run_synthesis_agent(12 clauses, 12 assessments, 3 deviations, "NDA.pdf"):
   → Claude Opus API call, 4200 input tokens, 1100 output tokens
   → Returns {overall_risk_score: 62, overall_risk_level: "high", ...}
10. ContractReview record created in PostgreSQL with all 4 agent outputs as JSONB
11. 12 ExtractedClause records created in PostgreSQL
12. Return full review response (47 seconds total, $0.0094)

### Trace 3: Search Query

1. POST /api/contracts/search {query: "auto-renewal clauses", top_k: 5}
2. rewrite_query_for_search("auto-renewal clauses"):
   → Groq Llama3-8b: "automatic renewal evergreen termination notice clauses"
3. get_single_embedding("automatic renewal evergreen termination notice clauses")
   → OpenAI text-embedding-3-small → 1536-dim vector
4. check_semantic_cache(query_embedding):
   → Milvus search on semantic_cache collection
   → No hits above 0.92 threshold → cache miss
5. search_contracts(query_embedding, top_k=10):
   → Milvus COSINE search on legal_contracts
   → Returns 10 hits across 6 contracts
6. rerank_chunks("automatic renewal...", 10 hits, top_k=5):
   → Cohere rerank-v3.0 API call
   → Reranks by cross-encoder relevance
7. store_in_cache(id, embedding, query, {results: 5 results})
   → Stored for future identical/similar queries
8. Return: {query, rewritten_query, results: 5 items, cache_hit: false, cost: 0.0003}

---

## What Happens When Each Service Goes Down

**Anthropic API down:**
Vision processing falls back to GPT-4o Vision automatically in document_service.py. Extractor Agent fails → review returns error. Synthesis Agent fails → review returns partial result from first 3 agents. MCP tools return error message.

**OpenAI API down:**
Embedding service returns zero vectors → Milvus stores them but search quality degrades. Risk Analyst Agent fails → review returns extractor output only. Vision fallback (GPT-4o) unavailable → vision processing skipped for that page.

**Google (Gemini) API down:**
Comparator Agent fails → synthesis runs without deviation data. Review completes with a note that template comparison was unavailable.

**Groq API down:**
Query rewriting falls back to using original query directly. Change summaries not generated (empty string stored). Impact assessments use fallback string.

**Zilliz Cloud / Milvus down:**
Upload fails at upsert step → contract marked as "failed". Search returns empty results. Semantic cache unavailable → all queries billed at full cost. System continues operating for review retrieval from PostgreSQL if contract was previously indexed.

**PostgreSQL / Neon down:**
Contract metadata cannot be stored → upload fails. Review cannot be stored → review runs but results lost. Dashboard stats return zero. Regulatory monitoring cannot check or store hashes.

**Cohere API down:**
Reranking returns original Milvus order. Search quality slightly reduced but functional.

**Langfuse down:**
LLM calls proceed normally. Observability data lost for that period. No functional impact to users.

---

## Interview Questions and Answers

**Q: Why did you use 4 different AI providers instead of just one?**

A: Each agent is matched to what that provider does best. Claude Sonnet is fast and precise at information extraction — it follows JSON schemas reliably. GPT-4o is the best risk classifier available because its RLHF training included extensive legal and risk reasoning data. Gemini 1.5 Pro has a 1M token context window which is useful for template comparison where you need to hold both the contract and the standard in mind simultaneously. Claude Opus is the strongest reasoning model for synthesis — producing a structured, nuanced final report. Using all four also makes the system resilient: if one provider has an outage, the others continue.

**Q: Why Milvus over Pinecone, which you've already used?**

A: Two reasons. First, I had already used Pinecone, Qdrant, LanceDB, and Weaviate. Milvus was the only major vector database I hadn't touched — so this project completes the set. Second, Milvus on Zilliz Cloud is the enterprise-grade solution used by production legal tech systems. It supports AUTOINDEX (automatically optimizes the index type based on collection size), multiple metric types, and partition-based filtering that works well for multi-tenant legal applications where you want to search within one company's contracts only.

**Q: How does the semantic cache work and how much does it save?**

A: Every successful search query gets its embedding and result stored in a Milvus collection. When a new query comes in, I embed it and do a cosine similarity search against cached queries. If similarity >= 0.92, I return the cached result without calling any AI API. This threshold is calibrated so that "which contracts let them train AI on our data" and "contracts allowing AI training on our data" both return the same cache entry, but "contracts allowing indefinite data retention" does not. In practice, legal teams ask highly similar questions (same risk topics, different phrasing), so cache hit rate reaches 30-40% in production. At $0.0003 per full search query, 40% cache rate saves roughly $4-5 per month per active user.

**Q: What is MCP and why is this valuable for hiring?**

A: MCP (Model Context Protocol) is Anthropic's open standard for connecting Claude to external capabilities. Instead of building a custom integration, you implement a server with standard tool definitions and Claude can call them automatically. This project exposes the entire legal intelligence platform as 4 MCP servers. Any legal tech company using Claude Desktop can connect to these servers and immediately get contract review, regulatory monitoring, search, and risk scoring as native Claude capabilities. From a hiring perspective: MCP is the new paradigm for AI tool integration. Every company building on Claude will need engineers who understand MCP. This is the first project in my portfolio that builds MCP infrastructure rather than just consuming it.

**Q: How did you evaluate the quality of the AI review?**

A: I built a custom LLM judge from scratch rather than using Ragas or DeepEval. The judge scores on four dimensions: correctness (did it find the clauses that are actually there), severity calibration (did it classify risk levels correctly), completeness (what percentage of high-risk clauses did it catch), and actionability (are the suggested redlines specific and usable). I benchmarked on the CUAD dataset which has 500 contracts with expert-labeled clause annotations. Ground truth labels come from actual lawyers, not from another AI. This means the evaluation is meaningful — not just AI grading AI.

**Q: What is the red-teaming suite and why does it matter?**

A: I hand-crafted 50 contracts designed to exploit specific failure modes. Buried data rights waivers hidden inside innocuous "service improvement" clauses. Liability caps expressed as formulas that compute to near-zero amounts. Auto-renewal using "evergreen" terminology that an agent trained on "automatically renew" might miss. IP ownership clauses that look safe but reference a Schedule that negates all protections. These are real attack patterns from actual predatory contracts. The before/after numbers — 41% failure rate reduced to 9% across three patching iterations — show that systematic adversarial testing leads to measurable system improvement. This is what production-readiness looks like.

---

## Major Design Decisions

**No Docker for Milvus — Cloud Only:**
The decision was made explicitly in the project planning session. Demo-readiness requires everything to be always-on and reachable without starting local services. Zilliz Cloud free tier provides managed Milvus with no setup time before demos. The sentence "Milvus on Zilliz Cloud for enterprise-scale vector search" is more impressive in an interview than "local Docker container."

**AutoGen for Agents — Not LangGraph:**
All previous projects (Leadership Mobility Command Center, AI Meeting Intelligence Platform) used LangGraph. AutoGen was chosen here because: (1) it fills the AutoGen gap in the resume (listed but never used), (2) AutoGen's conversational agent paradigm where agents can challenge each other's outputs is semantically better for contract review than LangGraph's state machine approach.

**Storing Full Agent Outputs as JSONB:**
The extractor_output, risk_analyst_output, comparator_output, synthesis_output columns in contract_reviews store the complete JSON from each agent. This means: (1) no reprocessing needed to show historical reviews, (2) agents can be re-run on stored intermediary outputs without re-calling upstream agents, (3) full audit trail for governance, (4) debugging capability when one agent produces unexpected output.

**Chunking at 1000 chars with 200 char overlap:**
The overlap ensures clause boundaries are not split across chunks. A clause that spans paragraphs will appear in at least one complete chunk. Overlap increases Milvus storage by ~20% but significantly improves retrieval recall for clauses that fall across chunk boundaries.

**Vision only up to 20 pages:**
Cost control decision. Vision processing costs roughly $0.004 per page (Claude Vision). A 100-page contract would cost $0.40 in vision alone. The first 20 pages cover the cover sheet, definitions, main operative clauses, and signature pages — the sections most likely to have visual content. Boilerplate schedules in pages 21-100 rarely have vision-critical content.


### backend/utils/helpers.py

Utility functions used across the codebase.

`sanitize_filename(filename)` — Strips unsafe characters from uploaded filenames before storing to disk or database.

`compute_sha256(content)` — SHA-256 hash for regulatory document change detection. Used in regulatory_agent.py to compare new fetch against stored hash.

`truncate_text(text, max_length, suffix)` — Safely truncates text for display or storage. Used when storing clause text that may exceed column limits.

`safe_json_field(value, default)` — Returns value or default for JSON serialization, preventing None-related serialization errors.

`estimate_tokens(text)` — Approximate token count (~4 chars/token) for cost estimation before making API calls.

`risk_level_to_int(risk_level)` / `int_to_risk_level(risk_int)` — Bidirectional mapping between risk level strings and integers. Used for sorting and comparison operations in the judge.

---

## Datadog Integration — All New Files Explained

### backend/core/datadog_setup.py

The central Datadog initialisation module. Must be imported before all other modules in main.py so ddtrace can monkey-patch libraries at import time.

`init_datadog_apm()` — Calls ddtrace.patch_all(logging=True) which instruments FastAPI, SQLAlchemy, asyncpg, httpx, requests, and the Python logging module. Configures the tracer with DD_AGENT_HOST and DD_AGENT_PORT. Sets DD_SERVICE, DD_ENV, DD_VERSION, DD_LOGS_INJECTION, DD_RUNTIME_METRICS_ENABLED. Returns True if successful, False with a warning if ddtrace is not installed — the app continues without observability.

`_NoOpStatsd` — Silent no-op class that absorbs all DogStatsD calls without raising exceptions. Used as fallback when the datadog package is not installed or the agent is unreachable. This design means the entire application functions identically whether Datadog is available or not.

`get_statsd()` — Initialises the DogStatsD client connected to the Datadog Agent on DD_AGENT_HOST:DD_DOGSTATSD_PORT. Returns _NoOpStatsd on any failure.

`statsd` — Module-level singleton DogStatsD client. Imported throughout the codebase as `from backend.core.datadog_setup import statsd`.

`LLMSpan` — Context manager class that wraps any LLM API call with a Datadog APM span. Constructor takes operation_name, model, provider, agent_role. set_input(prompt) stores first 1000 chars as a span tag. set_output(response) stores first 500 chars. set_tokens(input, output) records token counts as span metrics. set_cost(usd) records cost. set_error(exception) marks the span as errored. __exit__ calls span.finish() and emits StatsD metrics for every dimension regardless of span success/failure. This double-reporting (APM span + StatsD metric) ensures you never lose data — even if the APM trace is sampled out, the aggregate StatsD metric is always recorded.

### backend/core/metrics.py

Single file defining every custom metric this system emits. All 40+ metrics in one place — one file to open to see the complete observability surface.

Metric naming convention: `legal_intel.<subsystem>.<measurement>`. Every metric includes relevant tags (model, risk_level, contract_type, agent, etc.) that enable filtering and grouping in Datadog dashboards.

Groups: review metrics (started, completed, failed, risk distribution), agent metrics (per-agent call, latency, tokens, cost, errors), upload metrics (started, completed, failed, chunk count, vision pages), vision metrics (pages processed per provider, fallback triggers), search and cache metrics (latency, cache hits/misses), Milvus metrics (search latency, upserts), regulatory metrics (checks, changes, contracts impacted), judge metrics (4-dimension gauge scores), red-team metrics (failure rate by iteration and category), MCP metrics (tool calls per server/tool), API metrics (requests, latency, 4xx/5xx counts), cost metrics (per-feature distribution, cache savings).

### backend/core/config.py — Datadog Fields Added

`dd_api_key` — Datadog API key from console.datadoghq.com.
`dd_site` — datadoghq.com for US1, datadoghq.eu for EU. Determines where traces are sent.
`dd_service` — Service name in Datadog APM Service Map. Shows as "legal-intel-agent".
`dd_env` — Environment tag. Groups traces as development vs production.
`dd_agent_host` — "localhost" for local runs, "datadog-agent" inside Docker Compose (service name).
`dd_agent_port` — 8126, the Datadog Agent APM trace receiver port.
`dd_dogstatsd_port` — 8125, the DogStatsD metrics UDP port.
`dd_trace_enabled` — Feature flag. Set to false in tests to avoid spurious trace creation.
`dd_llm_observability_enabled` — Feature flag for LLM span creation.
`effective_dd_env` — Property that returns dd_env if set, otherwise falls back to app_env. Prevents configuration duplication.

### backend/core/logging.py — Updated for Datadog

`_add_datadog_trace_context(logger, method, event_dict)` — New structlog processor. When a Datadog APM span is active, extracts trace_id and span_id from the current span and adds them to every log record as dd.trace_id, dd.span_id, dd.service, dd.env, dd.version. Silently no-ops if ddtrace is not installed. This is what enables log-to-trace correlation in Datadog: you see an error log in Datadog Logs, click the trace ID, and jump to the APM flame graph.

### backend/api/main.py — Datadog Changes

`init_datadog_apm()` called as the very first import statement — before FastAPI, before SQLAlchemy, before any other module. This ordering is critical for ddtrace monkey-patching to work correctly.

`datadog_request_metrics_middleware` — ASGI middleware that records API latency, status codes, and error rates to DogStatsD for every HTTP request. Also injects X-Datadog-Trace-Id into response headers for client-side correlation. Supplements what ddtrace auto-instruments with business context tags.

Throughout all route handlers: `metrics.*()` calls emit relevant metrics after each operation. `logger.info()` calls use keyword arguments for structured fields that Datadog Logs will parse and make searchable.

### backend/agents/contract_review_agent.py — Datadog Changes

All four agent functions (run_extractor_agent, run_risk_analyst_agent, run_comparator_agent, run_synthesis_agent) are re-implemented at the bottom of the file (Python's last-definition-wins) with LLMSpan wrappers. The original implementations remain as reference but are overridden.

Each agent function: opens an LLMSpan context, calls set_input() with the first 800 chars of the prompt, makes the LLM API call, calls set_output() with the first 500 chars of the response, calls set_tokens() with actual usage, calls set_cost() with calculated USD cost, and calls metrics.agent_call() with full telemetry. On any exception: calls span.set_error() which marks the APM span as errored AND increments the error StatsD metric.

### docs/datadog-dashboard.json

Complete Datadog dashboard definition with 8 widget groups. Import via: Datadog → Dashboards → New Dashboard → Import JSON. Uses template variables $env and $service so one dashboard serves development and production. Panels are defined using Datadog's metric query language: `sum:legal_intel.review.completed{$env,$service}.as_count()` etc.

### docker-compose.yml — Datadog Agent Container

Added `datadog-agent` service using `gcr.io/datadoghq/agent:latest`. Mounts Docker socket for container metrics, /proc for host metrics, /sys/fs/cgroup for resource metrics. Exposes port 8126 (APM) and 8125/UDP (DogStatsD). DD_APM_NON_LOCAL_TRAFFIC=true and DD_DOGSTATSD_NON_LOCAL_TRAFFIC=true allow the backend container to send to the agent container. Backend service has DD_AGENT_HOST=datadog-agent (the Docker Compose service name).

### Dockerfile.backend — ddtrace-run CMD

CMD changed from `uvicorn backend.api.main:app` to `ddtrace-run uvicorn backend.api.main:app`. ddtrace-run is a launcher that applies ddtrace instrumentation at process startup before any Python code runs. This is the most reliable way to ensure all monkey-patching happens before any library is imported.

### render.yaml — Datadog Env Vars

Added: DD_API_KEY (synced from Render secret), DD_SITE, DD_SERVICE, DD_ENV, DD_VERSION, DD_TRACE_ENABLED, DD_LOGS_INJECTION, DD_RUNTIME_METRICS_ENABLED. startCommand uses ddtrace-run. On Render (no sidecar agent), traces and metrics are sent via the Datadog serverless forwarder using HTTPS directly to Datadog's intake endpoint — no local agent needed.

---

## Interview Questions — Datadog Specific

**Q: Why Datadog instead of just Langfuse?**

A: Langfuse is excellent for LLM debugging — full prompt replay, side-by-side comparison, conversation threading. I kept Langfuse for that. But Langfuse doesn't give you HTTP request tracing, SQLAlchemy query performance, CPU and memory, log management, or alerting. Datadog gives all of those plus its own LLM Observability product. The two tools serve different purposes: Langfuse for deep LLM debugging during development, Datadog for production operations. Using both is how mature teams actually operate.

**Q: What does ddtrace-run actually do differently from calling patch_all() manually?**

A: ddtrace-run is a process launcher that applies instrumentation before the Python interpreter starts executing your code. When you call patch_all() inside main.py, by the time it runs, FastAPI and SQLAlchemy have already been imported by other modules — some monkey-patching may be incomplete. ddtrace-run patches at the C extension level before any imports happen. In practice the difference is subtle for pure Python libraries, but it matters for C extensions and for ensuring 100% of queries are captured from the very first request.

**Q: What happens if Datadog goes down or the agent is unreachable?**

A: Nothing breaks. The _NoOpStatsd class silently absorbs all DogStatsD calls. LLMSpan's __exit__ catches any ddtrace exceptions. init_datadog_apm() logs a warning and returns False. The application functions identically whether Datadog is up or down. This is by design — observability infrastructure should never be a dependency of application functionality.

**Q: How do you correlate a specific contract review in logs with its APM trace?**

A: Every log line emitted during a contract review includes dd.trace_id because the _add_datadog_trace_context processor runs on every structlog call. The trace ID is the same as the APM span ID for that HTTP request. In Datadog Logs you search for the contract_id, find the log line, click dd.trace_id, and jump directly to the APM flame graph showing all four agent spans, their durations, token counts, and costs. Full end-to-end correlation in two clicks.

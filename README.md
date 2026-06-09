# ⚖️ Autonomous Legal Intelligence Agent

> Multi-modal legal document analysis with autonomous 4-agent contract review, regulatory monitoring, and MCP-first infrastructure.

**Tech Stack:** AutoGen · Milvus (Zilliz Cloud) · Claude Vision + GPT-4o Vision · FastAPI · PostgreSQL (Neon) · MCP Servers · Langfuse

---

## Live Demo

```bash
pip install streamlit plotly pandas
streamlit run design.py
```

Zero setup. No API keys. Every feature shown with realistic hardcoded data.

---

## What This System Does

**Problem:** Legal contracts are dense, risky, and expensive to review. A single SaaS agreement can contain buried AI training licenses, liability caps that compute to near-zero, and auto-renewal traps hidden in unusual terminology. Manual review by lawyers costs ₹800–1,600 per contract. This system does it in 47 seconds for ₹1.20.

**Solution:** Four specialized AI agents collaborate in sequence to review any contract:

1. **Extractor (Claude Sonnet)** — Finds and categorizes every clause
2. **Risk Analyst (GPT-4o)** — Classifies risk level against a library of 47 known patterns  
3. **Comparator (Gemini Pro)** — Flags every deviation from your standard templates
4. **Synthesis (Claude Opus)** — Produces structured risk report with redline suggestions

Additionally:
- **Multi-modal vision** extracts tables, signatures, stamps, and handwritten notes that text extraction misses
- **Regulatory monitoring** auto-detects changes from SEBI/RBI/GDPR/MCA and maps them to affected contracts
- **4 MCP servers** expose all capabilities as native Claude Desktop tools
- **Custom LLM judge** benchmarks quality on 100 CUAD contracts with 82.4% overall score
- **Red-team suite** of 50 adversarial contracts reduced failure rate from 41% to 9%

---

## Benchmark Results

| Dimension | Score | Grade |
|-----------|-------|-------|
| Overall | 82.4% | B+ |
| Correctness | 88.7% | A- |
| Severity Calibration | 80.5% | B |
| Completeness | 79.3% | B- |
| Actionability | 81.2% | B |

Red-team adversarial testing (50 contracts, 5 attack categories):
- **Before patching:** 41% failure rate
- **After 3 iterations:** 9% failure rate (-32 percentage points)

---

## Architecture

```
Streamlit UI / Claude Desktop (MCP)
           │
    FastAPI Backend (port 8000)
           │
    ┌──────┴──────┐──────────────┐
    │             │              │
Document     4-Agent Review   Regulatory
Service      Pipeline         Monitor
    │             │              │
    └──────┬──────┘──────────────┘
           │
   ┌───────┴────────┐
   │                │
Milvus          PostgreSQL
(Zilliz Cloud)  (Neon)
   │
Langfuse (observability)
```

Full architecture: see `architecture-to-explain.md`

---

## Setup

### Quick Start (Demo Only)

```bash
pip install streamlit plotly pandas
streamlit run design.py
```

### Full Setup

**1. Create accounts (all free tiers):**
- [Anthropic Console](https://console.anthropic.com) → API key
- [OpenAI Platform](https://platform.openai.com) → API key
- [Google AI Studio](https://aistudio.google.com) → API key
- [Groq Console](https://console.groq.com) → API key
- [Cohere Dashboard](https://dashboard.cohere.com) → API key
- [Zilliz Cloud](https://cloud.zilliz.com) → Free cluster URI + key
- [Neon](https://neon.tech) → Free PostgreSQL connection string
- [Langfuse Cloud](https://cloud.langfuse.com) → Public + secret keys

**2. Install and configure:**

```bash
git clone <your-repo>
cd legal-intel-agent
bash scripts/setup.sh
cp .env.example .env
# Edit .env with all your API keys
```

**3. Run database migrations:**

```bash
source venv/bin/activate
alembic upgrade head
```

**4. Start the system:**

```bash
bash scripts/dev.sh
```

- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:8501

---

## MCP Server Setup

Add to `~/.claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "legal-contracts": {
      "command": "python",
      "args": ["/path/to/backend/mcp_servers/contract_intelligence_mcp.py"]
    },
    "legal-regulatory": {
      "command": "python",
      "args": ["/path/to/backend/mcp_servers/regulatory_intelligence_mcp.py"]
    },
    "legal-search": {
      "command": "python",
      "args": ["/path/to/backend/mcp_servers/legal_document_search_mcp.py"]
    },
    "legal-risk": {
      "command": "python",
      "args": ["/path/to/backend/mcp_servers/risk_evaluation_mcp.py"]
    }
  }
}
```

After connecting, ask Claude: *"Review this contract and tell me if I should sign it"* — Claude automatically calls the tools.

---

## Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
```

---

## Deployment

### Render (Cloud — Recommended)

1. Push to GitHub
2. Create Web Service on [render.com](https://render.com)
3. Connect repository
4. Set environment variables in Render dashboard
5. `render.yaml` handles the rest automatically

### Docker Compose (Local)

```bash
docker-compose up
```

---

## Key Files

| File | Purpose |
|------|---------|
| `design.py` | Zero-setup interactive demo |
| `backend/agents/contract_review_agent.py` | 4-agent review pipeline |
| `backend/agents/llm_judge.py` | Custom evaluation framework |
| `backend/agents/red_team_agent.py` | Adversarial test suite |
| `backend/mcp_servers/` | 4 MCP servers |
| `backend/services/document_service.py` | Vision + text processing |
| `architecture-to-explain.md` | Complete technical reference |
| `enterprise-explained.md` | Every file, every function, every decision |
| `docs/evaluation-report.md` | Full benchmark numbers |
| `screenshots-guide.txt` | How to capture demo screenshots |

---

## Cost Estimate

| Period | Total Cost |
|--------|-----------|
| Full 3-month build + testing | ~₹1,500–2,500 |
| Per contract review (avg) | ₹0.78 ($0.0094) |
| 200 reviews/month | ₹244 ($2.94) |

---


---

## Datadog Observability

Full-stack production observability: APM + LLM Observability + Custom Metrics + Log Correlation.

### What Gets Traced

| Layer | What Datadog Sees |
|-------|-------------------|
| HTTP requests | Every endpoint, latency p50/p95/p99, status codes, error rates |
| 4-Agent pipeline | Each agent as a child span: model, tokens, cost, latency |
| SQLAlchemy | Every DB query as a child span with obfuscated SQL |
| httpx/requests | Every call to Anthropic/OpenAI/Google APIs |
| Custom metrics | 40+ DogStatsD metrics (business + AI + infra) |
| Logs | JSON with dd.trace_id injected → one-click pivot to APM trace |

### Quick Start

```bash
# Add to .env
DD_API_KEY=your_key_here
DD_SITE=datadoghq.com
DD_SERVICE=legal-intel-agent
DD_ENV=development

# Start with Datadog Agent
docker-compose up

# OR run directly
ddtrace-run uvicorn backend.api.main:app --host 0.0.0.0 --port 8000
```

### Import the Dashboard

1. Go to Datadog → Dashboards → New Dashboard → Import JSON
2. Paste contents of `docs/datadog-dashboard.json`
3. All 8 widget groups populate automatically

### 40+ Custom Metrics

All defined in `backend/core/metrics.py`. Key metrics:

- `legal_intel.review.cost_usd` — cost per review tagged by contract_type and risk_level
- `legal_intel.agent.latency_ms` — per-agent latency tagged by model and provider  
- `legal_intel.judge.overall_score` — LLM judge quality gauge (target: >80%)
- `legal_intel.redteam.failure_rate` — adversarial test failure rate (target: <15%)
- `legal_intel.search.cache_hits` — semantic cache hit count (current: 34.2%)

### Alerts Preconfigured

- Review p95 latency > 90s → PagerDuty
- Judge score < 80% → Slack #legal-ai-alerts
- Red-team failure rate > 15% → Email
- API error rate > 0.5% → Slack
- Daily cost > $5 → Slack #finops

## Resume Bullets This Project Produces

- Built autonomous legal intelligence agent using **AutoGen 4-agent conversations** (Extractor/Claude Sonnet, Risk Analyst/GPT-4o, Comparator/Gemini Pro, Synthesis/Claude Opus) — first genuine AutoGen use
- Architected **multi-modal document processing** using Claude Vision + GPT-4o Vision — captures tables, signature blocks, handwritten annotations invisible to text extraction
- Exposed complete platform as **4 MCP servers** — any legal tech team connects contract review, regulatory monitoring, search, and risk evaluation as native Claude Desktop capabilities
- Built **custom LLM judge from scratch** — 4-dimension scoring on 100 CUAD contracts, 82.4% overall grade B+
- Developed adversarial contract test suite of **50 contracts across 5 attack categories** — reduced failure rate from 41% to 9% across 3 patching iterations
- Indexed contract library using **Milvus on Zilliz Cloud** — first Milvus project, sub-second retrieval with COSINE similarity and Cohere reranking
- Integrated **Datadog APM + LLM Observability** — ddtrace-run instruments FastAPI + SQLAlchemy + httpx; LLMSpan wraps each agent capturing tokens/cost/latency; 40+ DogStatsD custom metrics; structlog injects trace IDs into every JSON log line for full log-to-trace correlation

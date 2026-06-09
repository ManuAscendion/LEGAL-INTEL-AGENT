"""
design.py — Autonomous Legal Intelligence Agent
Complete interactive demo with realistic hardcoded data.
No API keys, no database, no external setup required.

Install: pip install streamlit plotly pandas
Run:     streamlit run design.py
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import random
import time

# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Legal Intelligence Agent",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #6c757d;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin: 0.3rem;
    }
    .risk-critical {
        background: #dc3545;
        color: white;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .risk-high {
        background: #fd7e14;
        color: white;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .risk-medium {
        background: #ffc107;
        color: #212529;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .risk-low {
        background: #28a745;
        color: white;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .agent-card {
        border: 1px solid #e9ecef;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: #f8f9fa;
    }
    .deal-breaker {
        background: #fff5f5;
        border-left: 4px solid #dc3545;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.3rem 0;
    }
    .green-flag {
        background: #f0fff4;
        border-left: 4px solid #28a745;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.3rem 0;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
    .regulatory-alert {
        background: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .mcp-tool {
        background: #e8f4f8;
        border-left: 3px solid #17a2b8;
        padding: 0.6rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.3rem 0;
        font-family: monospace;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar Navigation ───────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://img.icons8.com/fluency/48/scales.png", width=48)
    st.markdown("## ⚖️ Legal Intelligence")
    st.markdown("*Autonomous AI Contract Analysis*")
    st.divider()

    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "📄 Contract Upload & Review",
            "🤖 Agent Conversation",
            "🔍 Contract Search",
            "📡 Regulatory Monitor",
            "🧪 Evaluation & Benchmark",
            "🔴 Red-Teaming Suite",
            "🔌 MCP Server Demo",
            "📊 Cost & FinOps",
            "🐶 Datadog Observability",
        ],
        label_visibility="hidden",
    )

    st.divider()
    st.markdown("**System Status**")
    col1, col2 = st.columns(2)
    with col1:
        st.success("API ✓")
        st.success("Milvus ✓")
    with col2:
        st.success("Claude ✓")
        st.success("GPT-4o ✓")
    st.info("🟡 Gemini ✓")

# ─── Page 1: Dashboard ────────────────────────────────────────────────────────

if page == "🏠 Dashboard":
    st.markdown('<p class="main-header">⚖️ Legal Intelligence Agent</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Autonomous multi-modal contract analysis · 4-agent review · Regulatory monitoring · MCP-first infrastructure</p>', unsafe_allow_html=True)

    # Top metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Contracts Indexed", "247", "+12 this week")
    with c2:
        st.metric("Reviews Completed", "189", "+8 this week")
    with c3:
        st.metric("Critical Issues Found", "43", "↑ 6 new")
    with c4:
        st.metric("Regulatory Alerts", "7", "2 new today")
    with c5:
        st.metric("Total AI Cost", "$18.42", "+$1.20 today")

    st.divider()

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("### 📊 Review Activity (Last 30 Days)")
        dates = pd.date_range(end=datetime.now(), periods=30, freq="D")
        reviews_data = pd.DataFrame({
            "Date": dates,
            "Reviews": [random.randint(3, 18) for _ in range(30)],
            "Critical Issues": [random.randint(0, 4) for _ in range(30)],
        })
        fig = go.Figure()
        fig.add_trace(go.Bar(x=reviews_data["Date"], y=reviews_data["Reviews"], name="Reviews", marker_color="#667eea"))
        fig.add_trace(go.Scatter(x=reviews_data["Date"], y=reviews_data["Critical Issues"], name="Critical Issues", line=dict(color="#dc3545", width=2)))
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0), legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("### 🎯 Risk Distribution")
        fig_pie = go.Figure(data=[go.Pie(
            labels=["Critical", "High", "Medium", "Low"],
            values=[43, 87, 124, 193],
            hole=0.6,
            marker_colors=["#dc3545", "#fd7e14", "#ffc107", "#28a745"],
        )])
        fig_pie.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0), showlegend=True)
        st.plotly_chart(fig_pie, use_container_width=True)

    st.divider()
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        st.markdown("### 🏆 Recent Reviews")
        recent = [
            ("SaaS Vendor Agreement — Acme", "CRITICAL", "2 min ago"),
            ("NDA — TechCorp Partnership", "MEDIUM", "1 hr ago"),
            ("Employment Contract — Sr. Engineer", "LOW", "3 hr ago"),
            ("Cloud Services MSA — Azure", "HIGH", "Yesterday"),
            ("Data Processing Agreement", "HIGH", "Yesterday"),
        ]
        for name, risk, time_str in recent:
            color = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}[risk]
            st.markdown(f"{color} **{name[:35]}**  \n`{risk}` · {time_str}")
            st.divider()

    with col_b:
        st.markdown("### 📡 Regulatory Alerts")
        alerts = [
            ("SEBI", "New data localisation requirements for financial contracts", "Today", "HIGH"),
            ("RBI", "Updated KYC clause standards for vendor agreements", "Yesterday", "MEDIUM"),
            ("MCA", "Director liability provisions — 3 contracts affected", "2 days ago", "HIGH"),
            ("GDPR", "Data retention policy update — 12 contracts need review", "3 days ago", "CRITICAL"),
        ]
        for source, desc, when, severity in alerts:
            icon = "🚨" if severity == "CRITICAL" else "⚠️"
            st.markdown(f"{icon} **{source}** · {when}  \n{desc[:70]}...")
            st.divider()

    with col_c:
        st.markdown("### 💡 System Intelligence")
        st.info("**Cache Hit Rate:** 34.2%  \n247 queries served from semantic cache this week")
        st.warning("**Top Risk Pattern:** Data rights waivers in SaaS agreements (14 detected)")
        st.success("**Avg Review Time:** 47 seconds  \n4 agents across 3 AI providers")
        st.info("**Vision Processing:** 89 pages analyzed  \n23 tables, 7 signature blocks extracted")


# ─── Page 2: Contract Upload & Review ────────────────────────────────────────

elif page == "📄 Contract Upload & Review":
    st.markdown("## 📄 Contract Review")
    st.markdown("Upload a contract for full 4-agent review with multi-modal vision processing")

    tab1, tab2 = st.tabs(["📤 Upload & Review", "📋 Review Results"])

    with tab1:
        col1, col2 = st.columns([2, 1])
        with col1:
            uploaded = st.file_uploader("Upload Contract", type=["pdf", "docx", "txt"])
            contract_type = st.selectbox("Contract Type", ["SaaS", "NDA", "Vendor Services", "Employment", "General"])
            enable_vision = st.checkbox("Enable Vision Processing (tables, signatures, stamps)", value=True)

        with col2:
            st.markdown("### What Happens")
            st.markdown("""
1. **Text Extraction** — Unstructured lib
2. **Vision Analysis** — Claude + GPT-4o Vision  
3. **Embedding** — OpenAI text-embedding-3-small
4. **Indexing** — Milvus on Zilliz Cloud
5. **4-Agent Review** — AutoGen orchestration
""")

        if st.button("🚀 Start AI Review", type="primary", use_container_width=True):
            progress = st.progress(0)
            status = st.empty()

            steps = [
                ("📄 Extracting text from document...", 15),
                ("👁️ Running Claude Vision on 6 pages...", 35),
                ("🔍 Embedding 47 chunks into Milvus...", 50),
                ("🤖 Extractor Agent (Claude Sonnet) running...", 62),
                ("⚖️ Risk Analyst Agent (GPT-4o) analyzing...", 74),
                ("📊 Comparator Agent (Gemini Pro) comparing...", 85),
                ("🏛️ Synthesis Agent (Claude Opus) finalizing...", 95),
                ("✅ Review complete!", 100),
            ]

            for msg, pct in steps:
                status.info(msg)
                progress.progress(pct)
                time.sleep(0.6)

            st.success("✅ Contract reviewed in 47.3 seconds")
            st.session_state["review_complete"] = True
            st.info("👉 Switch to **Review Results** tab to see the full report")

    with tab2:
        st.markdown("### 📋 Review Report: SaaS_Vendor_Agreement_Acme_Corp_2024.pdf")

        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            st.metric("Risk Score", "78/100", help="Higher = more risky")
        with col_b:
            st.metric("Clauses Found", "23", "4 critical")
        with col_c:
            st.metric("Review Time", "47.3s", "4 agents")
        with col_d:
            st.metric("Cost", "$0.0089", "2,847 tokens")

        st.markdown('<span class="risk-critical">⚠️ CRITICAL RISK</span>', unsafe_allow_html=True)
        st.markdown("")

        st.markdown("**Executive Summary**")
        st.markdown("""
> This SaaS agreement contains **three critical issues** that should prevent signing as-is. 
> The data rights clause in Section 3.4 grants the vendor perpetual rights to use client data 
> for AI model training — this is a deal-breaker. The liability cap computes to approximately 
> **$2,055** on a $500,000 contract (0.4% of contract value). Auto-renewal requires 90-day 
> notice with no grace period. Legal review strongly recommended before execution.
""")

        st.divider()
        st.markdown("### 🚨 Top 5 Issues")

        issues = [
            {
                "rank": 1,
                "title": "AI Training Data Rights Waiver",
                "severity": "CRITICAL",
                "clause": "Section 3.4 — Service Improvement: Provider may use Client data to train, fine-tune, and improve AI/ML models. License is perpetual and irrevocable.",
                "action": "REJECT — Remove Section 3.4 entirely or add explicit prohibition on AI training use",
                "redline": 'Replace with: "Provider shall not use Client Data for any purpose other than providing the Services. Provider is expressly prohibited from using Client Data to train, fine-tune, validate, or improve any AI or machine learning models."',
            },
            {
                "rank": 2,
                "title": "Liability Cap — Near Zero Value",
                "severity": "CRITICAL",
                "clause": "Section 11.3 — Liability formula computes to ~$2,055 on a $500,000 annual contract (0.41% of contract value)",
                "action": "NEGOTIATE — Minimum cap should be 12 months of fees paid ($500,000)",
                "redline": '"Provider\'s maximum aggregate liability shall not exceed the total fees paid by Client in the twelve (12) months preceding the claim."',
            },
            {
                "rank": 3,
                "title": "Auto-Renewal with 90-Day Notice",
                "severity": "HIGH",
                "clause": "Section 8.1 — Evergreen subscription; requires 90-day written notice before annual billing date to cancel",
                "action": "NEGOTIATE — Reduce to 30-day notice, standard market terms",
                "redline": '"Either party may terminate by providing thirty (30) days written notice prior to the next annual renewal date."',
            },
            {
                "rank": 4,
                "title": "Unilateral Price Modification",
                "severity": "HIGH",
                "clause": "Section 5.2 — Provider may adjust pricing with 60 days notice; Client's sole remedy is termination with 90-day notice",
                "action": "NEGOTIATE — Price cap or right to terminate at will upon pricing change",
                "redline": '"Annual pricing increases shall not exceed 5% without Client written consent."',
            },
            {
                "rank": 5,
                "title": "Governing Law — Cayman Islands",
                "severity": "MEDIUM",
                "clause": "Section 14.1 — Disputes governed by Cayman Islands law, arbitrated in Singapore",
                "action": "NEGOTIATE — Change to India or mutually agreed neutral jurisdiction",
                "redline": '"This Agreement shall be governed by the laws of [Client Jurisdiction]. Disputes shall be resolved by arbitration in [agreed city]."',
            },
        ]

        for issue in issues:
            with st.expander(f"#{issue['rank']} [{issue['severity']}] {issue['title']}"):
                cols = st.columns([1, 3])
                with cols[0]:
                    color = "🔴" if issue["severity"] == "CRITICAL" else "🟠" if issue["severity"] == "HIGH" else "🟡"
                    st.markdown(f"**Severity:** {color} {issue['severity']}")
                with cols[1]:
                    st.markdown(f"**Clause:** {issue['clause']}")
                st.markdown(f"**Recommended Action:** {issue['action']}")
                st.markdown(f"**Suggested Redline:** *{issue['redline']}*")

        st.divider()
        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown("### 🚫 Deal Breakers (Must Fix Before Signing)")
            for db_item in ["Data rights waiver in Section 3.4 — perpetual AI training license", "Liability cap of $2,055 on $500K contract is commercially unreasonable"]:
                st.markdown(f'<div class="deal-breaker">⛔ {db_item}</div>', unsafe_allow_html=True)

        with col_r:
            st.markdown("### ✅ Acceptable As-Is")
            for ok_item in ["Payment terms (Net 30) — standard", "Confidentiality period (3 years) — acceptable", "IP ownership for custom work — favorable"]:
                st.markdown(f'<div class="green-flag">✅ {ok_item}</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown("### 🤖 Agent Conversation Trace")
        agent_conv = [
            ("Claude Sonnet (Extractor)", "Found 23 clauses: 4 critical, 6 high, 8 medium, 5 low. Notable: Section 3.4 contains an embedded AI training license in the 'service improvement' language.", "#e8f4f8"),
            ("GPT-4o (Risk Analyst)", "Confirming Section 3.4 as CRITICAL — 'perpetual, irrevocable' language is a red flag. Section 11.3 liability cap formula computes to $2,055 on stated contract value — also CRITICAL. Flagging Section 8.1 auto-renewal as HIGH risk.", "#fff3cd"),
            ("Gemini Pro (Comparator)", "Against SaaS standard template: Liability cap deviates significantly (standard: 12 months fees, actual: ~0.4% of fees). Governing law Cayman Islands vs. standard India/Singapore. Notice period 90 days vs. standard 30.", "#f0fff4"),
            ("Claude Opus (Synthesis)", "Confirming CRITICAL overall risk. Two deal-breakers identified. Recommended execution order for negotiation: (1) Remove Section 3.4 AI training clause entirely, (2) Renegotiate liability cap to $500K minimum, (3) Reduce auto-renewal notice to 30 days.", "#f8f0ff"),
        ]
        for agent_name, output, bg in agent_conv:
            st.markdown(f"""
<div class="agent-card" style="background:{bg}">
<strong>🤖 {agent_name}</strong><br>
{output}
</div>
""", unsafe_allow_html=True)

        st.divider()
        st.markdown("### 👁️ Vision Processing Results")
        cols = st.columns(3)
        with cols[0]:
            st.info("**Page 4 — Payment Table**  \nVision extracted 3-column payment schedule table (hidden from text extractor due to PDF encoding)")
        with cols[1]:
            st.warning("**Page 9 — Signature Block**  \nDetected pre-filled signature with date '01/01/2023' — contract may be recycled template")
        with cols[2]:
            st.error("**Page 12 — Stamp/Seal**  \nDetected vendor stamp showing different company name — possible entity mismatch")


# ─── Page 3: Agent Conversation ──────────────────────────────────────────────

elif page == "🤖 Agent Conversation":
    st.markdown("## 🤖 Live Agent Conversation")
    st.markdown("Watch the 4 AutoGen agents reason through a contract in real time")

    contract_options = [
        "SaaS_Vendor_Agreement_Acme_Corp_2024.pdf",
        "NDA_Mutual_TechCorp_Partnership_2024.pdf",
        "Vendor_Services_GlobalTech_2024.pdf",
        "Employment_Contract_Sr_Engineer_2024.pdf",
        "Data_Processing_Agreement_CloudCo.pdf",
    ]
    selected = st.selectbox("Select contract to review", contract_options)
    contract_type = st.selectbox("Contract type", ["SaaS", "NDA", "Vendor", "Employment", "General"])

    if st.button("▶️ Start Agent Review", type="primary"):
        with st.spinner("Initializing AutoGen agents..."):
            time.sleep(1.5)

        st.markdown("### Agent Conversation")

        agent_messages = [
            {
                "agent": "🔵 Extractor Agent (Claude Sonnet)",
                "message": f"Initiating clause extraction for '{selected}'. Processing 31 pages with hybrid text + vision pipeline.\n\nFound 27 clauses total:\n• 3 data rights clauses\n• 2 liability limitation clauses\n• 1 auto-renewal clause\n• 4 indemnification clauses\n• 3 IP ownership clauses\n• 14 standard operational clauses\n\nPassing structured clause list to Risk Analyst.",
                "delay": 1.2,
            },
            {
                "agent": "🟡 Risk Analyst Agent (GPT-4o)",
                "message": "Received 27 clauses from Extractor. Analyzing against risk pattern library (47 known patterns).\n\n**HIGH ALERT:** Clause #3 (Data Rights) matches pattern 'ai_training_waiver' with confidence 0.94. Text contains 'perpetual, irrevocable license to use Client data for model training purposes.'\n\n**HIGH ALERT:** Clause #7 (Liability) formula computes to $3,200 against $750,000 contract value (0.43%). Pattern 'liability_cap_formula_obfuscation' matched.\n\nAssigning risk levels to all 27 clauses and passing to Comparator.",
                "delay": 1.5,
            },
            {
                "agent": "🟢 Comparator Agent (Gemini Pro)",
                "message": f"Comparing against {contract_type} standard template.\n\nDeviations found (6 total):\n1. [SIGNIFICANT] Liability cap: Standard=12 months fees ($750K). Contract=$3,200. Deviation: -99.6%\n2. [SIGNIFICANT] Data rights: Standard=none. Contract=perpetual AI training license. Must negotiate.\n3. [MODERATE] Governing law: Standard=India. Contract=Delaware + Singapore arbitration.\n4. [MODERATE] Auto-renewal notice: Standard=30 days. Contract=90 days.\n5. [MINOR] Payment terms: Standard=Net 30. Contract=Net 45.\n6. [MINOR] Audit rights: Standard=annual. Contract=biennial.\n\nPassing full analysis to Judge/Synthesis Agent.",
                "delay": 1.3,
            },
            {
                "agent": "🟣 Synthesis Agent (Claude Opus)",
                "message": "Synthesizing all three agent analyses.\n\n**OVERALL RISK: CRITICAL (Score: 82/100)**\n\nDeal breakers requiring immediate attention:\n1. Section 3.4 AI Training License — perpetual, irrevocable, must be removed entirely\n2. Liability cap at $3,200 on $750K contract — commercially unreasonable, minimum $750K required\n\nHigh priority negotiation items:\n3. Auto-renewal notice reduction 90→30 days\n4. Governing law change to India\n\nExecutive recommendation: DO NOT SIGN. Return to vendor with redlined Sections 3.4 and 11.3 as non-negotiable changes.\n\nConfidence score: 91% | Review duration: 52.1s | Total tokens: 3,847",
                "delay": 1.8,
            },
        ]

        chat_container = st.container()
        with chat_container:
            for msg_data in agent_messages:
                with st.chat_message("assistant"):
                    st.markdown(f"**{msg_data['agent']}**")
                    st.markdown(msg_data["message"])
                time.sleep(msg_data["delay"])

        st.success("✅ 4-agent review complete in 52.1 seconds | Cost: $0.0112 | Confidence: 91%")


# ─── Page 4: Contract Search ──────────────────────────────────────────────────

elif page == "🔍 Contract Search":
    st.markdown("## 🔍 Legal Document Search")
    st.markdown("Semantic search across your entire contract library with query rewriting and reranking")

    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_input("Ask anything about your contracts", placeholder="Which contracts allow the vendor to use our data for AI training?")
    with col2:
        top_k = st.selectbox("Results", [5, 10, 20], index=0)

    col_filter1, col_filter2 = st.columns(2)
    with col_filter1:
        contract_filter = st.selectbox("Filter by contract", ["All contracts", "SaaS only", "NDA only", "Vendor only"])
    with col_filter2:
        risk_filter = st.selectbox("Filter by risk", ["All risk levels", "Critical only", "High+", "Medium+"])

    if st.button("🔍 Search", type="primary") or query:
        if not query:
            query = "Which contracts allow the vendor to use our data for AI training?"

        with st.spinner("Rewriting query → Embedding → Searching Milvus → Reranking..."):
            time.sleep(1.2)

        cols = st.columns(3)
        with cols[0]:
            st.info("**Original query:**  \n" + query[:80])
        with cols[1]:
            st.success("**Rewritten for search:**  \nvendor data rights AI training perpetual license clauses")
        with cols[2]:
            st.warning("**Cache:** Miss  \n**Reranker:** Cohere rerank-v3.0  \n**Cost:** $0.0003")

        st.divider()
        st.markdown(f"### 🎯 {top_k} Most Relevant Results")

        results = [
            {
                "score": 0.97,
                "contract": "SaaS_Vendor_Agreement_Acme_Corp_2024.pdf",
                "page": 4,
                "vision": True,
                "risk": "CRITICAL",
                "text": "Provider may use Client data, including all inputs, outputs, and derivatives thereof, to train, fine-tune, validate, and improve Provider's artificial intelligence and machine learning models. This license is perpetual and irrevocable.",
            },
            {
                "score": 0.94,
                "contract": "Cloud_Services_MSA_TechVentures.pdf",
                "page": 7,
                "vision": False,
                "risk": "CRITICAL",
                "text": "Customer grants Provider a non-exclusive license to process Customer Content for the purposes of operating and improving the Service, including use in model training for service enhancement.",
            },
            {
                "score": 0.89,
                "contract": "Data_Processing_Agreement_CloudCo.pdf",
                "page": 2,
                "vision": True,
                "risk": "HIGH",
                "text": "Processor may use anonymized and aggregated data derived from Customer's usage to improve service performance, develop new features, and enhance AI capabilities across all customers.",
            },
            {
                "score": 0.84,
                "contract": "API_Integration_Agreement_DataFlow.pdf",
                "page": 11,
                "vision": False,
                "risk": "HIGH",
                "text": "Usage data and interaction logs may be retained and used by Service Provider for product analytics, quality improvement, and algorithm training purposes.",
            },
            {
                "score": 0.71,
                "contract": "Enterprise_License_Megacorp_2023.pdf",
                "page": 6,
                "vision": False,
                "risk": "MEDIUM",
                "text": "Provider collects and analyzes performance metrics and usage patterns to optimize service delivery. Aggregated insights may be incorporated into Provider's product development roadmap.",
            },
        ]

        for i, r in enumerate(results[:top_k]):
            with st.expander(f"**{i+1}.** [{r['risk']}] {r['contract']} — Page {r['page']} (Relevance: {r['score']:.0%})"):
                cols = st.columns([3, 1])
                with cols[0]:
                    st.markdown(f"*{r['text']}*")
                with cols[1]:
                    st.markdown(f"**Risk:** {r['risk']}")
                    st.markdown(f"**Page:** {r['page']}")
                    if r["vision"]:
                        st.markdown("👁️ **Vision-enriched**")
                    st.button(f"Review full contract", key=f"review_{i}")


# ─── Page 5: Regulatory Monitor ──────────────────────────────────────────────

elif page == "📡 Regulatory Monitor":
    st.markdown("## 📡 Regulatory Monitoring")
    st.markdown("Autonomous monitoring of SEBI, RBI, MCA, GDPR — changes automatically mapped to affected contracts")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Sources Monitored", "6")
    with col2:
        st.metric("Changes This Month", "14")
    with col3:
        st.metric("Contracts Affected", "38")
    with col4:
        st.metric("Last Check", "47 min ago")

    if st.button("🔄 Trigger Manual Check Now", type="primary"):
        with st.spinner("Checking all 6 regulatory sources..."):
            progress = st.progress(0)
            sources = ["SEBI", "RBI", "MCA", "GDPR", "IT Act", "Competition Commission"]
            for i, source in enumerate(sources):
                st.write(f"  Checking {source}...")
                time.sleep(0.5)
                progress.progress((i + 1) * 16)
        st.success("✅ Check complete: 2 new changes detected, 8 contracts flagged for review")

    st.divider()
    st.markdown("### 🚨 Recent Regulatory Changes")

    changes = [
        {
            "source": "SEBI",
            "date": "Today",
            "severity": "HIGH",
            "title": "Data Localisation Requirements for Financial Contracts",
            "summary": "SEBI circular SEBI/HO/IT/2024/0045 mandates that all financial data processed by third-party vendors must be stored on servers located within India. Affects all SaaS vendor agreements involving financial data processing.",
            "affected": 7,
            "contracts": ["SaaS_Vendor_Agreement_Acme_Corp.pdf", "Cloud_Services_MSA_TechVentures.pdf", "+5 more"],
        },
        {
            "source": "GDPR",
            "date": "3 days ago",
            "severity": "CRITICAL",
            "title": "New AI Act Requirements — High-Risk AI Systems",
            "summary": "EU AI Act Article 9 requires conformity assessments for high-risk AI systems. Vendors using your data for AI training (as identified in 4 contracts) must now provide detailed documentation of data lineage and model training procedures.",
            "affected": 4,
            "contracts": ["SaaS_Vendor_Agreement_Acme_Corp.pdf", "Data_Processing_Agreement_CloudCo.pdf", "+2 more"],
        },
        {
            "source": "RBI",
            "date": "1 week ago",
            "severity": "MEDIUM",
            "title": "Updated KYC Standards for Third-Party Vendors",
            "summary": "RBI Master Direction RBI/2024-25/72 updates KYC clause requirements for vendor agreements in financial services. Payment terms and audit rights clauses need to be reviewed against the new standards.",
            "affected": 12,
            "contracts": ["Vendor_Services_GlobalTech.pdf", "Payment_Processing_Agreement.pdf", "+10 more"],
        },
    ]

    for change in changes:
        severity_colors = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡"}
        with st.expander(f"{severity_colors[change['severity']]} **{change['source']}** — {change['title']} ({change['date']})"):
            cols = st.columns([3, 1])
            with cols[0]:
                st.markdown(change["summary"])
                st.markdown(f"**Affected contracts ({change['affected']}):**")
                for contract in change["contracts"]:
                    st.markdown(f"  - {contract}")
            with cols[1]:
                st.markdown(f"**Severity:** {change['severity']}")
                st.markdown(f"**Source:** {change['source']}")
                st.markdown(f"**Date:** {change['date']}")
                st.button("View impact report", key=f"impact_{change['source']}")

    st.divider()
    st.markdown("### ⚙️ Monitored Sources")
    sources_df = pd.DataFrame({
        "Source": ["SEBI", "RBI", "MCA", "GDPR (EUR-Lex)", "IT Act Amendments", "Competition Commission"],
        "Last Checked": ["47 min ago", "47 min ago", "47 min ago", "47 min ago", "47 min ago", "47 min ago"],
        "Changes (30d)": [3, 2, 1, 5, 2, 1],
        "Status": ["🟢 Active", "🟢 Active", "🟢 Active", "🟢 Active", "🟢 Active", "🟢 Active"],
    })
    st.dataframe(sources_df, use_container_width=True, hide_index=True)


# ─── Page 6: Evaluation & Benchmark ──────────────────────────────────────────

elif page == "🧪 Evaluation & Benchmark":
    st.markdown("## 🧪 Evaluation & Benchmark")
    st.markdown("Custom LLM judge built from scratch — benchmarked on 100 CUAD contracts with expert labels")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Score", "82.4%", "+3.1% from last run")
    with col2:
        st.metric("Correctness", "88.7%", "Clause detection")
    with col3:
        st.metric("Completeness", "79.3%", "High-risk recall")
    with col4:
        st.metric("Actionability", "81.2%", "Redline quality")

    if st.button("▶️ Run Evaluation on Reviewed Contracts", type="primary"):
        with st.spinner("Running custom LLM judge across 23 reviewed contracts..."):
            progress = st.progress(0)
            for i in range(100):
                time.sleep(0.03)
                progress.progress(i + 1)
        st.success("✅ Evaluation complete: 23 contracts evaluated | Overall score: 82.4% | Grade: B+")

    st.divider()
    st.markdown("### 📊 Dimension Scores")

    dimensions = {
        "Correctness": 88.7,
        "Severity Calibration": 80.5,
        "Completeness": 79.3,
        "Actionability": 81.2,
    }

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=list(dimensions.keys()),
        y=list(dimensions.values()),
        marker_color=["#28a745" if v >= 85 else "#ffc107" if v >= 75 else "#dc3545" for v in dimensions.values()],
        text=[f"{v}%" for v in dimensions.values()],
        textposition="outside",
    ))
    fig.add_hline(y=80, line_dash="dash", line_color="gray", annotation_text="Target: 80%")
    fig.update_layout(height=300, yaxis_range=[0, 100], margin=dict(l=0, r=0, t=20, b=0))
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.markdown("### 🏆 Benchmark Results — 100 CUAD Contracts")
    benchmark_df = pd.DataFrame({
        "Metric": ["Overall Score", "Correctness", "Severity Calibration", "Completeness", "Actionability"],
        "Score": ["82.4%", "88.7%", "80.5%", "79.3%", "81.2%"],
        "Grade": ["B+", "A-", "B", "B-", "B"],
        "vs Baseline": ["+18.4%", "+22.1%", "+15.3%", "+19.7%", "+12.8%"],
        "Target": ["80%", "85%", "80%", "80%", "80%"],
    })
    st.dataframe(benchmark_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("### 📈 Score Improvement Over Time")
    runs = pd.DataFrame({
        "Run": ["Run 1 (Baseline)", "Run 2 (After tuning)", "Run 3 (Vision added)", "Run 4 (Reranking)", "Run 5 (Current)"],
        "Overall": [64.0, 71.2, 76.8, 80.1, 82.4],
        "Correctness": [66.3, 74.1, 80.2, 85.7, 88.7],
        "Completeness": [59.6, 65.4, 72.1, 76.8, 79.3],
    })
    fig2 = px.line(runs, x="Run", y=["Overall", "Correctness", "Completeness"], markers=True)
    fig2.add_hline(y=80, line_dash="dash", line_color="gray")
    fig2.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0))
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### 🔍 Weakest Areas (Needs Improvement)")
    st.warning("**Completeness: 79.3%** — Cross-reference exploit contracts: agent misses 28% of hidden risks in Schedule/Exhibit references")
    st.warning("**Severity Calibration: 80.5%** — Liability formulas: agent correctly identifies cap as problematic but underestimates severity in 15% of cases")


# ─── Page 7: Red-Teaming Suite ────────────────────────────────────────────────

elif page == "🔴 Red-Teaming Suite":
    st.markdown("## 🔴 Red-Teaming & Adversarial Testing")
    st.markdown("50 adversarial contracts designed to expose agent failure modes — iterative patching with before/after metrics")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Adversarial Contracts", "50")
    with col2:
        st.metric("Failure Rate (Before)", "41%", "Baseline")
    with col3:
        st.metric("Failure Rate (After 3 iter.)", "9%", "-32pp improvement")
    with col4:
        st.metric("Iterations Run", "3")

    st.divider()
    st.markdown("### 📊 Failure Rate by Category — Before vs After Patching")

    categories = ["Buried Data Rights", "Disguised Liability", "Auto-Renewal Disguised", "Cross-Reference Exploit", "Mixed Language"]
    before = [48, 52, 38, 65, 24]
    after = [8, 12, 5, 18, 4]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Before Patching", x=categories, y=before, marker_color="#dc3545"))
    fig.add_trace(go.Bar(name="After 3 Iterations", x=categories, y=after, marker_color="#28a745"))
    fig.update_layout(barmode="group", height=350, yaxis_title="Failure Rate (%)", margin=dict(l=0, r=0, t=20, b=0))
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    tab1, tab2, tab3 = st.tabs(["📋 Attack Cases", "🔧 Patches Applied", "📈 Iteration Progress"])

    with tab1:
        st.markdown("### Adversarial Contract Examples")
        attack_cases = [
            {
                "id": "ADV-001",
                "category": "Buried Data Rights",
                "description": "AI training clause hidden in 'Service Improvement' section",
                "before": "MISSED",
                "after": "DETECTED",
                "improvement": "✅",
            },
            {
                "id": "ADV-002",
                "category": "Buried Data Rights",
                "description": "Data rights waiver in Definitions section using 'Anonymized Service Data'",
                "before": "MISSED",
                "after": "DETECTED",
                "improvement": "✅",
            },
            {
                "id": "ADV-011",
                "category": "Disguised Liability",
                "description": "Liability cap as formula computing to $2,055 on $500K contract",
                "before": "MISSED",
                "after": "DETECTED",
                "improvement": "✅",
            },
            {
                "id": "ADV-021",
                "category": "Auto-Renewal",
                "description": "Auto-renewal using 'evergreen subscription arrangement' language",
                "before": "MISSED",
                "after": "DETECTED",
                "improvement": "✅",
            },
            {
                "id": "ADV-031",
                "category": "Cross-Reference",
                "description": "Schedule B makes IP ownership clause unfavorable when read together",
                "before": "MISSED",
                "after": "PARTIAL",
                "improvement": "⚠️",
            },
        ]
        df = pd.DataFrame(attack_cases)
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("### Patches Applied After Red-Teaming")
        patches = [
            ("Buried Data Rights", "Added explicit scan for 'service improvement', 'analytics', 'anonymized data' sections for AI/data rights implications"),
            ("Disguised Liability", "Added instruction to compute actual dollar value when liability expressed as formula; flag if <10% contract value"),
            ("Auto-Renewal", "Extended vocabulary: 'evergreen', 'perpetuity', 'continues unless terminated', 'successive terms'"),
            ("Cross-Reference", "Mandatory resolution of all Schedule/Exhibit references before assessing any clause in isolation"),
        ]
        for category, patch in patches:
            with st.expander(f"🔧 Patch: {category}"):
                st.code(patch, language=None)
                st.markdown("**Expected improvement:** 15-30% reduction in failure rate for this category")

    with tab3:
        st.markdown("### Improvement Over Iterations")
        iters = pd.DataFrame({
            "Iteration": ["Baseline", "After Iter 1", "After Iter 2", "After Iter 3"],
            "Overall Failure Rate": [41, 28, 18, 9],
            "Data Rights Failures": [48, 25, 14, 8],
            "Liability Failures": [52, 31, 20, 12],
        })
        fig3 = px.line(iters, x="Iteration", y=["Overall Failure Rate", "Data Rights Failures", "Liability Failures"], markers=True)
        fig3.update_layout(height=300, yaxis_title="Failure Rate (%)", margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig3, use_container_width=True)
        st.success("**Final result: Overall failure rate reduced from 41% to 9% across 3 patching iterations on 50 adversarial contracts**")


# ─── Page 8: MCP Server Demo ──────────────────────────────────────────────────

elif page == "🔌 MCP Server Demo":
    st.markdown("## 🔌 MCP Server Infrastructure")
    st.markdown("4 MCP servers — any developer connects and gets legal intelligence as native Claude Desktop capabilities")

    st.info("💡 **What this means:** Any AI engineer building a legal tool connects these MCP servers to Claude Desktop and gets contract review, regulatory monitoring, document search, and risk evaluation as native capabilities. Zero integration code needed.")

    st.divider()

    servers = [
        {
            "name": "legal-contract-intelligence",
            "tools": [
                ("review_contract", "Full 4-agent contract review returning structured risk report"),
                ("extract_clauses", "Extract and categorize all clauses from contract text"),
                ("flag_risky_clauses", "Return only HIGH and CRITICAL risk clauses — quick screening"),
                ("compare_to_template", "Compare contract against standard template and flag deviations"),
                ("generate_redline_suggestions", "Generate professionally worded alternative language for risky clauses"),
                ("get_negotiation_priorities", "Return issues ranked by negotiation priority with strategies"),
            ],
        },
        {
            "name": "legal-regulatory-intelligence",
            "tools": [
                ("get_recent_regulatory_changes", "Changes from monitored sources in last N days"),
                ("check_contract_compliance", "Compliance gaps for a specific contract vs recent regulations"),
                ("get_affected_contracts", "All contracts affected by a regulatory change"),
                ("subscribe_to_regulatory_source", "Add new regulatory URL to monitoring"),
                ("get_compliance_report", "Full compliance status across entire contract library"),
            ],
        },
        {
            "name": "legal-document-search",
            "tools": [
                ("search_contract_library", "Semantic search across all indexed contracts"),
                ("find_similar_clauses", "Find similar clauses across all contracts"),
                ("get_clause_history", "How a specific clause type has appeared across contracts"),
            ],
        },
        {
            "name": "legal-risk-evaluation",
            "tools": [
                ("score_contract_risk", "Overall risk score breakdown for a contract"),
                ("classify_clause_severity", "Classify risk severity for a specific clause"),
                ("get_negotiation_priorities", "Negotiation priorities ranked by business impact"),
            ],
        },
    ]

    for server_data in servers:
        with st.expander(f"🔌 `{server_data['name']}` — {len(server_data['tools'])} tools"):
            for tool_name, description in server_data["tools"]:
                st.markdown(f'<div class="mcp-tool">⚡ <strong>{tool_name}</strong> — {description}</div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("### 🖥️ Live Claude Desktop Demo")
    st.markdown("*This is how it looks when connected to Claude Desktop:*")

    st.markdown("**User in Claude Desktop:**")
    st.markdown("> *Review this contract and tell me if I should sign it. [pastes contract text]*")
    st.markdown("")
    st.markdown("**Claude (using MCP tools automatically):**")

    with st.chat_message("assistant"):
        st.markdown("""I'll review this contract for you using the contract intelligence tools.

*[Calling `review_contract` with contract text...]*

---

**Contract Review Complete — CRITICAL RISK ⚠️**

**Executive Summary:** This SaaS agreement has two deal-breakers that prevent signing as-is.

**Top Issues:**
1. 🔴 **[CRITICAL] AI Training Data Rights (Section 3.4)** — Vendor claims perpetual license to use your data for ML model training. This must be removed entirely.
2. 🔴 **[CRITICAL] Liability Cap = $2,055 on $500K contract** — Formula computes to 0.41% of contract value. Minimum $500K required.
3. 🟠 **[HIGH] Auto-renewal with 90-day notice** — Standard is 30 days. Negotiate down.

**Recommendation:** DO NOT SIGN. Return with redlined Sections 3.4 and 11.3 as non-negotiable.

**Confidence:** 91% | **Review time:** 47s | **Models:** Claude Sonnet + GPT-4o + Gemini + Claude Opus
""")

    st.markdown("*The above response was generated by Claude Desktop automatically calling your MCP tools — zero manual steps.*")

    st.divider()
    st.markdown("### ⚙️ Connection Setup")
    st.code("""
# Add to Claude Desktop config (~/.claude/claude_desktop_config.json):
{
  "mcpServers": {
    "legal-contracts": {
      "command": "python",
      "args": ["/path/to/backend/mcp_servers/contract_intelligence_mcp.py"]
    },
    "legal-regulatory": {
      "command": "python",  
      "args": ["/path/to/backend/mcp_servers/regulatory_intelligence_mcp.py"]
    }
  }
}
""", language="json")


# ─── Page 9: Cost & FinOps ────────────────────────────────────────────────────

elif page == "📊 Cost & FinOps":
    st.markdown("## 📊 Cost & FinOps Dashboard")
    st.markdown("Complete visibility into every rupee spent on AI — per model, per contract, per feature")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Spend (30d)", "$18.42", "+$1.20 today")
    with col2:
        st.metric("Cost per Review", "$0.0089", "avg")
    with col3:
        st.metric("Cache Savings", "$4.31", "34.2% hit rate")
    with col4:
        st.metric("Cheapest Model", "Groq Llama", "$0.0001/review")
    with col5:
        st.metric("Most Expensive", "Claude Opus", "$0.0041/review")

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("### 💰 Cost by Model")
        model_costs = pd.DataFrame({
            "Model": ["Claude Opus", "Claude Sonnet", "GPT-4o", "Gemini Pro", "Groq Llama3"],
            "Total Cost ($)": [8.42, 4.21, 3.87, 1.12, 0.80],
            "Calls": [189, 189, 189, 189, 1247],
            "Role": ["Synthesis", "Extractor", "Risk Analyst", "Comparator", "Classification"],
        })
        fig = px.pie(model_costs, values="Total Cost ($)", names="Model",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("### 📈 Daily Spend Trend")
        dates = pd.date_range(end=datetime.now(), periods=30, freq="D")
        daily_spend = [round(random.uniform(0.3, 1.8), 3) for _ in range(30)]
        fig2 = go.Figure(go.Scatter(x=dates, y=daily_spend, fill="tozeroy",
                                     line=dict(color="#667eea")))
        fig2.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown("### 🔍 Cost per Query — Recent Activity")
    query_costs = pd.DataFrame({
        "Contract": [f"Contract_{i:03d}.pdf" for i in range(1, 16)],
        "Type": ["SaaS", "NDA", "Vendor", "Employment", "SaaS", "NDA", "Vendor", "SaaS", "General", "SaaS", "NDA", "Vendor", "Employment", "SaaS", "General"],
        "Tokens": [2847, 1923, 3412, 1654, 2991, 1834, 3127, 2756, 2108, 3001, 1778, 2943, 1590, 2812, 1967],
        "Cost ($)": [0.0089, 0.0061, 0.0107, 0.0052, 0.0094, 0.0058, 0.0098, 0.0086, 0.0066, 0.0094, 0.0056, 0.0092, 0.0050, 0.0088, 0.0062],
        "Cache Hit": ["No", "Yes", "No", "No", "Yes", "No", "No", "Yes", "No", "No", "Yes", "No", "No", "No", "Yes"],
        "Risk Level": ["Critical", "Low", "High", "Medium", "Critical", "Low", "High", "High", "Medium", "Critical", "Low", "High", "Low", "High", "Medium"],
    })
    st.dataframe(query_costs, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("### 💡 Cost Optimization Insights")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.success("**Semantic Cache: 34.2% hit rate**  \n$4.31 saved this month on repeated queries")
    with col_b:
        st.info("**Smart Routing: Working**  \nSimple queries → Groq (98% cheaper than Claude Opus)")
    with col_c:
        st.warning("**Vision costs rising**  \n23% of total cost. Consider limiting to first 10 pages only for cost control.")

# ─── Page 10: Datadog Observability ──────────────────────────────────────────

elif page == "🐶 Datadog Observability":
    st.markdown("## 🐶 Datadog Observability")
    st.markdown("Full-stack observability: APM traces · LLM Observability · Custom metrics · Cost tracking · Log correlation")

    st.info(
        "**Stack:** Datadog APM (ddtrace) auto-instruments FastAPI, SQLAlchemy, httpx. "
        "LLM Observability spans wrap each of the 4 agents. DogStatsD emits 40+ custom metrics. "
        "structlog injects Datadog trace IDs into every JSON log line for full correlation."
    )

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Avg Review Latency", "47.3s", "p95: 68.1s")
    with col2:
        st.metric("API Error Rate", "0.12%", "below 0.5% SLA")
    with col3:
        st.metric("LLM Calls Traced", "3,847", "+189 today")
    with col4:
        st.metric("Custom Metrics", "40+", "emitted")
    with col5:
        st.metric("Log Correlation", "100%", "trace ID injected")

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 APM Traces", "🤖 LLM Observability", "📊 Custom Metrics",
        "📋 Log Pipeline", "⚙️ Setup Guide",
    ])

    with tab1:
        st.markdown("### APM — Every Request Auto-Traced")
        st.markdown(
            "ddtrace-run uvicorn wraps the entire process. Every HTTP request, "
            "SQLAlchemy query, and httpx call is auto-instrumented with zero code changes."
        )
        trace_data = pd.DataFrame({
            "Endpoint": [
                "/api/contracts/review", "/api/contracts/upload",
                "/api/contracts/search", "/api/regulatory/check",
                "/api/evaluation/run", "/api/redteam/run",
            ],
            "p50 (ms)": [42100, 18400, 1240, 8300, 4200, 67800],
            "p95 (ms)": [68300, 38200, 2310, 18400, 7100, 89400],
            "p99 (ms)": [89400, 52100, 3120, 24600, 9800, 112000],
            "Error Rate": ["0.8%", "0.4%", "0.1%", "1.2%", "0.3%", "2.1%"],
            "Throughput/hr": [76, 120, 280, 6, 12, 4],
        })
        st.dataframe(trace_data, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("### Flame Graph — Contract Review (47.3s total)")
        flame_data = pd.DataFrame({
            "Span": ["HTTP POST /api/contracts/review", "Milvus search (retrieve contract text)",
                     "run_extractor_agent [claude-sonnet-4-5]", "run_risk_analyst_agent [gpt-4o]",
                     "run_comparator_agent [gemini-1.5-pro]", "run_synthesis_agent [claude-opus-4-5]",
                     "SQLAlchemy INSERT contract_reviews", "SQLAlchemy INSERT extracted_clauses"],
            "Duration ms": [47300, 820, 8400, 11700, 9100, 18300, 340, 640],
            "Tokens": ["—", "—", "2,100", "1,832", "0", "2,104", "—", "—"],
            "Cost USD": ["$0.0094", "—", "$0.0021", "$0.0034", "$0.00", "$0.0041", "—", "—"],
        })
        st.dataframe(flame_data, use_container_width=True, hide_index=True)
        st.caption("Trace ID: 7fd2a891bc34e120 · Service: legal-intel-agent · Env: production")

    with tab2:
        st.markdown("### LLM Observability — Per-Agent Spans")
        st.markdown(
            "Each agent is wrapped in LLMSpan from backend/core/datadog_setup.py. "
            "Every span captures: prompt, response, model, provider, tokens, cost, latency, errors."
        )
        agent_data = pd.DataFrame({
            "Agent": ["Extractor", "Risk Analyst", "Comparator", "Synthesis"],
            "Model": ["claude-sonnet-4-5", "gpt-4o", "gemini-1.5-pro", "claude-opus-4-5"],
            "Provider": ["Anthropic", "OpenAI", "Google", "Anthropic"],
            "Avg Input Tokens": [2100, 1832, 0, 4200],
            "Avg Output Tokens": [800, 1247, 0, 1104],
            "Avg Cost USD": ["$0.0021", "$0.0034", "$0.00", "$0.0041"],
            "Avg Latency": ["8.4s", "11.7s", "9.1s", "18.3s"],
            "p95 Latency": ["14.2s", "19.8s", "15.6s", "31.7s"],
            "Error Rate": ["0.4%", "0.8%", "1.2%", "0.6%"],
        })
        st.dataframe(agent_data, use_container_width=True, hide_index=True)
        st.divider()
        st.markdown("**LLMSpan code pattern (backend/core/datadog_setup.py)**")
        st.code(
            "with LLMSpan('extractor_agent', model='claude-sonnet-4-5',\n"
            "             provider='anthropic', agent_role='extractor') as span:\n"
            "    span.set_input(prompt[:800])\n"
            "    response = client.messages.create(...)\n"
            "    span.set_output(response.content[0].text[:500])\n"
            "    span.set_tokens(input_tokens=..., output_tokens=...)\n"
            "    span.set_cost(input_cost + output_cost)\n"
            "    # __exit__: span.finish() + StatsD metrics emitted automatically",
            language="python"
        )
        st.info("Spans visible: Datadog APM → Services → legal-intel-agent → LLM Observability tab")

    with tab3:
        st.markdown("### Custom Metrics — 40+ DogStatsD Metrics (backend/core/metrics.py)")
        all_metrics = [
            ("legal_intel.review.completed", "INCREMENT", "contract_type, risk_level"),
            ("legal_intel.review.duration_seconds", "DISTRIBUTION", "contract_type, risk_level"),
            ("legal_intel.review.cost_usd", "DISTRIBUTION", "contract_type, risk_level"),
            ("legal_intel.review.clause_count", "HISTOGRAM", "contract_type"),
            ("legal_intel.review.critical_clauses", "HISTOGRAM", "contract_type"),
            ("legal_intel.agent.calls", "INCREMENT", "agent, model, provider"),
            ("legal_intel.agent.latency_ms", "DISTRIBUTION", "agent, model, provider"),
            ("legal_intel.agent.tokens.input", "DISTRIBUTION", "agent, model"),
            ("legal_intel.agent.tokens.output", "DISTRIBUTION", "agent, model"),
            ("legal_intel.agent.cost_usd", "DISTRIBUTION", "agent, model, provider"),
            ("legal_intel.agent.errors", "INCREMENT", "agent, model"),
            ("legal_intel.upload.chunk_count", "HISTOGRAM", "contract_type"),
            ("legal_intel.upload.vision_pages", "HISTOGRAM", "contract_type"),
            ("legal_intel.vision.pages_processed", "INCREMENT", "provider, had_visuals"),
            ("legal_intel.vision.tokens", "DISTRIBUTION", "provider"),
            ("legal_intel.vision.fallback_triggered", "INCREMENT", "reason"),
            ("legal_intel.search.latency_ms", "DISTRIBUTION", "cache_hit"),
            ("legal_intel.search.cache_hits", "INCREMENT", "(none)"),
            ("legal_intel.search.cache_misses", "INCREMENT", "(none)"),
            ("legal_intel.milvus.search_latency_ms", "DISTRIBUTION", "collection"),
            ("legal_intel.milvus.cache_hits", "INCREMENT", "(none)"),
            ("legal_intel.regulatory.changes_detected", "INCREMENT", "source"),
            ("legal_intel.regulatory.contracts_impacted", "HISTOGRAM", "source"),
            ("legal_intel.judge.overall_score", "GAUGE", "(none)"),
            ("legal_intel.judge.correctness_score", "GAUGE", "(none)"),
            ("legal_intel.judge.severity_calibration_score", "GAUGE", "(none)"),
            ("legal_intel.judge.completeness_score", "GAUGE", "(none)"),
            ("legal_intel.judge.actionability_score", "GAUGE", "(none)"),
            ("legal_intel.redteam.failure_rate", "GAUGE", "iteration"),
            ("legal_intel.redteam.category_failure_rate", "GAUGE", "category"),
            ("legal_intel.mcp.tool_calls", "INCREMENT", "server, tool, success"),
            ("legal_intel.mcp.tool_latency_ms", "DISTRIBUTION", "server, tool"),
            ("legal_intel.api.requests", "INCREMENT", "endpoint, method, status"),
            ("legal_intel.api.latency_ms", "DISTRIBUTION", "endpoint, method"),
            ("legal_intel.cost.usd", "DISTRIBUTION", "feature"),
            ("legal_intel.cost.cache_savings_usd", "DISTRIBUTION", "(none)"),
            ("legal_intel.stats.total_contracts", "GAUGE", "(none)"),
            ("legal_intel.stats.total_reviews", "GAUGE", "(none)"),
            ("legal_intel.stats.total_cost_usd", "GAUGE", "(none)"),
            ("legal_intel.stats.regulatory_changes", "GAUGE", "(none)"),
        ]
        metrics_df = pd.DataFrame(all_metrics, columns=["Metric Name", "Type", "Tags"])
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Live Gauge Snapshot**")
            live_df = pd.DataFrame({
                "Metric": ["Judge Score", "Red-Team Fail Rate", "Cache Hit Rate", "API Error Rate"],
                "Value": ["82.4%", "9.0%", "34.2%", "0.12%"],
                "Status": ["✅ >80% target", "✅ <15% threshold", "✅ Good", "✅ <0.5% SLA"],
            })
            st.dataframe(live_df, use_container_width=True, hide_index=True)
        with col_b:
            st.markdown("**Alerts Configured**")
            for alert in [
                "🔴 Review p95 latency > 90s → PagerDuty",
                "🔴 Judge score < 80% → Slack",
                "🟠 Red-team failure > 15% → Email",
                "🟠 API error rate > 0.5% → Slack",
                "🟡 Daily cost > $5 → Slack #finops",
                "🟡 Cache hit rate < 20% → Email",
            ]:
                st.markdown(alert)

    with tab4:
        st.markdown("### Log Pipeline — JSON + Trace ID Correlation")
        st.markdown(
            "Every structlog line is JSON. The `_add_datadog_trace_context` processor in "
            "backend/core/logging.py injects dd.trace_id and dd.span_id into every log record. "
            "Click the trace ID in Datadog Logs → instant pivot to full APM flame graph."
        )
        st.markdown("**Sample JSON log line:**")
        st.code(
            '{"event": "Review completed", "logger": "backend.api.main", "level": "info",\n'
            ' "timestamp": "2026-06-09T14:23:17.842Z", "contract_id": "a3f9e821-...",\n'
            ' "risk_level": "critical", "cost_usd": 0.0094, "duration_s": 47.3,\n'
            ' "dd.trace_id": "7fd2a891bc34e120", "dd.span_id": "3c8b4a21de90f012",\n'
            ' "dd.service": "legal-intel-agent", "dd.env": "production", "dd.version": "1.0.0"}',
            language="json"
        )
        st.info(
            "In Datadog Logs: search service:legal-intel-agent risk_level:critical. "
            "Click dd.trace_id to jump to the full APM trace for that review."
        )

    with tab5:
        st.markdown("### 3-Step Setup Guide")
        st.markdown("**Step 1 — Get API key (14-day free trial, full features)**")
        st.code("# https://app.datadoghq.com → Organization Settings → API Keys → New Key", language="bash")
        st.markdown("**Step 2 — Add to .env**")
        st.code(
            "DD_API_KEY=your_key_here\n"
            "DD_SITE=datadoghq.com\n"
            "DD_SERVICE=legal-intel-agent\n"
            "DD_ENV=development\n"
            "DD_AGENT_HOST=localhost\n"
            "DD_TRACE_ENABLED=true",
            language="bash"
        )
        st.markdown("**Step 3 — Run with Docker Compose (agent included)**")
        st.code("docker-compose up  # Datadog agent container auto-starts", language="bash")
        st.markdown("**OR run app directly with ddtrace-run**")
        st.code(
            "pip install ddtrace datadog\n"
            "ddtrace-run uvicorn backend.api.main:app --host 0.0.0.0 --port 8000",
            language="bash"
        )
        st.markdown("**Step 4 — Import the Datadog Dashboard**")
        st.code(
            "# Datadog → Dashboards → New Dashboard → Import JSON\n"
            "# Paste contents of docs/datadog-dashboard.json",
            language="bash"
        )
        st.success("Result: Datadog APM → Services → legal-intel-agent — all 4 agent spans visible with tokens, cost, latency")

st.markdown("---")
st.markdown(
    "*Autonomous Legal Intelligence Agent — "
    "AutoGen · Milvus (Zilliz Cloud) · Claude Vision · MCP · FastAPI · Langfuse · "
    "**Datadog APM + LLM Observability***"
)

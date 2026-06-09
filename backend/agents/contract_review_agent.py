import json
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.core.datadog_setup import LLMSpan
from backend.core import metrics

logger = get_logger(__name__)

# Risk patterns library for Risk Analyst agent
RISK_PATTERNS = {
    "data_rights": {
        "keywords": ["use your data", "train", "improve our services", "anonymized data", "aggregate data"],
        "risk_level": "critical",
        "description": "Vendor can use your data for AI training or product improvement",
    },
    "liability_cap_missing": {
        "keywords": ["unlimited liability", "no cap", "shall not limit"],
        "risk_level": "high",
        "description": "No liability cap specified — exposure is unlimited",
    },
    "liability_cap_low": {
        "keywords": ["liability", "cap", "limited to", "not exceed", "maximum"],
        "risk_level": "medium",
        "description": "Liability cap may be insufficient relative to contract value",
    },
    "auto_renewal": {
        "keywords": ["automatically renew", "auto-renew", "unless terminated", "automatic renewal"],
        "risk_level": "high",
        "description": "Contract auto-renews — must track and cancel proactively",
    },
    "unilateral_modification": {
        "keywords": ["may modify", "reserves the right to change", "at our discretion", "without notice"],
        "risk_level": "high",
        "description": "Vendor can unilaterally modify terms without your consent",
    },
    "ip_ownership_risk": {
        "keywords": ["all intellectual property", "work for hire", "assign all rights", "owns all"],
        "risk_level": "critical",
        "description": "IP ownership may transfer to vendor — review carefully",
    },
    "governing_law_unfavorable": {
        "keywords": ["laws of", "jurisdiction", "courts of", "arbitration in"],
        "risk_level": "medium",
        "description": "Governing law or dispute venue may be unfavorable",
    },
    "indemnification_broad": {
        "keywords": ["indemnify", "hold harmless", "defend", "indemnification"],
        "risk_level": "high",
        "description": "Broad indemnification obligations — scope needs review",
    },
    "termination_restrictive": {
        "keywords": ["termination for convenience", "30 days notice", "60 days", "without cause"],
        "risk_level": "medium",
        "description": "Termination notice period or conditions may be restrictive",
    },
    "confidentiality_weak": {
        "keywords": ["confidential information", "non-disclosure", "proprietary"],
        "risk_level": "medium",
        "description": "Confidentiality protections need careful review",
    },
}

STANDARD_CLAUSES = {
    "nda": {
        "confidentiality_period": "2 years",
        "scope": "both parties",
        "governing_law": "jurisdiction of company headquarters",
        "permitted_disclosure": "legal requirement or court order",
    },
    "saas": {
        "uptime_sla": "99.9%",
        "data_ownership": "customer retains all data ownership",
        "termination_notice": "30 days",
        "liability_cap": "12 months of fees paid",
        "governing_law": "company jurisdiction",
    },
    "vendor": {
        "payment_terms": "net 30",
        "liability_cap": "contract value",
        "ip_ownership": "customer owns all custom work",
        "termination_for_cause": "14 days notice",
    },
}


def run_extractor_agent(contract_text: str) -> Dict[str, Any]:
    """AutoGen Extractor Agent — identifies and lists all clauses by type."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

        system_prompt = """You are a legal clause extraction specialist. Your role is to carefully read a contract and identify every meaningful clause, categorizing it by type.

For each clause found, extract:
1. clause_type: The category (e.g., "liability_cap", "data_rights", "termination", "governing_law", "indemnification", "ip_ownership", "confidentiality", "payment_terms", "auto_renewal", "sla", "warranty")
2. clause_text: The exact text of the clause (first 500 chars)
3. page_indicator: Any section number or location reference
4. notes: Any notable characteristics

Return a JSON object with a "clauses" array. Be thorough — miss nothing."""

        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=3000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": f"Extract all clauses from this contract:\n\n{contract_text[:15000]}",
                }
            ],
        )

        text = response.content[0].text
        # Parse JSON from response
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                result = json.loads(text[start:end])
            else:
                result = {"clauses": []}
        except json.JSONDecodeError:
            result = {"clauses": [], "raw_output": text[:2000]}

        result["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
        result["model"] = "claude-sonnet-4-5"
        logger.info("Extractor agent complete", clauses_found=len(result.get("clauses", [])))
        return result

    except Exception as e:
        logger.error("Extractor agent failed", error=str(e))
        return {"clauses": [], "error": str(e), "tokens_used": 0}


def run_risk_analyst_agent(clauses: List[Dict], contract_context: str = "") -> Dict[str, Any]:
    """AutoGen Risk Analyst Agent — classifies risk for each clause."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)

        # Build pattern context
        pattern_summary = json.dumps(RISK_PATTERNS, indent=2)

        system_prompt = f"""You are a legal risk analyst specializing in contract risk assessment. 
        
You have access to these known risk patterns:
{pattern_summary[:3000]}

For each clause provided, assess:
1. risk_level: "low", "medium", "high", or "critical"
2. risk_reasoning: Specific explanation of why this risk level
3. risk_patterns_matched: Which patterns from the library were triggered
4. financial_exposure: Estimated financial risk if applicable

Return a JSON object with "risk_assessments" array, one per clause. Be specific and actionable."""

        clauses_text = json.dumps(clauses[:30], indent=2)[:8000]

        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=3000,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Assess risk for these clauses:\n{clauses_text}",
                },
            ],
            response_format={"type": "json_object"},
        )

        result = json.loads(response.choices[0].message.content)
        result["tokens_used"] = response.usage.total_tokens
        result["model"] = "gpt-4o"
        logger.info("Risk analyst complete", assessments=len(result.get("risk_assessments", [])))
        return result

    except Exception as e:
        logger.error("Risk analyst agent failed", error=str(e))
        return {"risk_assessments": [], "error": str(e), "tokens_used": 0}


def run_comparator_agent(
    clauses: List[Dict],
    contract_type: str = "saas",
) -> Dict[str, Any]:
    """AutoGen Comparator Agent — compares clauses against standard templates."""
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.google_api_key)
        model = genai.GenerativeModel("gemini-1.5-pro")

        standard = STANDARD_CLAUSES.get(contract_type, STANDARD_CLAUSES["saas"])
        standard_text = json.dumps(standard, indent=2)

        clauses_text = json.dumps(clauses[:20], indent=2)[:6000]

        prompt = f"""You are a contract comparison specialist. Compare the provided contract clauses against the standard template below.

STANDARD TEMPLATE FOR {contract_type.upper()} CONTRACTS:
{standard_text}

CONTRACT CLAUSES TO COMPARE:
{clauses_text}

For each deviation from the standard, provide:
1. clause_type: What type of clause
2. deviation: What is different from standard
3. standard_says: What the standard template says
4. contract_says: What this contract says
5. severity: "minor", "moderate", or "significant"
6. recommended_action: "accept", "negotiate", "reject", or "seek_legal_review"

Return JSON with "deviations" array."""

        response = model.generate_content(prompt)
        text = response.text

        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                result = json.loads(text[start:end])
            else:
                result = {"deviations": []}
        except json.JSONDecodeError:
            result = {"deviations": [], "raw_output": text[:2000]}

        result["model"] = "gemini-1.5-pro"
        result["tokens_used"] = 0  # Gemini doesn't expose token count same way
        logger.info("Comparator agent complete", deviations=len(result.get("deviations", [])))
        return result

    except Exception as e:
        logger.error("Comparator agent failed", error=str(e))
        return {"deviations": [], "error": str(e), "tokens_used": 0}


def run_synthesis_agent(
    clauses: List[Dict],
    risk_assessments: List[Dict],
    deviations: List[Dict],
    contract_filename: str = "",
) -> Dict[str, Any]:
    """AutoGen Synthesis Agent — produces final structured risk report."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

        # Count risk levels
        risk_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        for assessment in risk_assessments:
            level = assessment.get("risk_level", "low").lower()
            if level in risk_counts:
                risk_counts[level] += 1

        context = {
            "total_clauses": len(clauses),
            "risk_counts": risk_counts,
            "deviations_count": len(deviations),
            "top_risks": [a for a in risk_assessments if a.get("risk_level") in ["high", "critical"]][:10],
            "top_deviations": [d for d in deviations if d.get("severity") in ["moderate", "significant"]][:10],
        }

        system_prompt = """You are a senior legal counsel synthesizing a contract review report. 

Based on the analysis provided, create a comprehensive but concise risk report that includes:
1. overall_risk_score: 0-100 (higher = more risky)
2. overall_risk_level: "low", "medium", "high", or "critical"
3. executive_summary: 2-3 sentence summary for C-suite
4. top_5_issues: Array of the 5 most important issues, each with:
   - issue_title
   - description
   - severity
   - specific_clause_text (excerpt)
   - recommended_action
   - suggested_redline (alternative language if applicable)
5. negotiation_priorities: Ordered list of what to negotiate first
6. deal_breakers: Any clauses that should prevent signing as-is
7. acceptable_as_is: Clauses that are fine and don't need negotiation
8. confidence_score: 0-100 confidence in this assessment

Return as JSON."""

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=3000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": f"Synthesize the contract review for '{contract_filename}':\n\n{json.dumps(context, indent=2)[:8000]}",
                }
            ],
        )

        text = response.content[0].text
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                result = json.loads(text[start:end])
            else:
                result = {"overall_risk_level": "medium", "executive_summary": text[:500]}
        except json.JSONDecodeError:
            result = {"overall_risk_level": "medium", "executive_summary": text[:500]}

        result["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
        result["model"] = "claude-opus-4-5"
        logger.info("Synthesis agent complete", risk_level=result.get("overall_risk_level"))
        return result

    except Exception as e:
        logger.error("Synthesis agent failed", error=str(e))
        return {
            "overall_risk_level": "unknown",
            "executive_summary": "Review failed — please retry",
            "error": str(e),
            "tokens_used": 0,
        }


async def run_full_contract_review(
    contract_text: str,
    contract_id: str,
    contract_filename: str,
    contract_type: str = "saas",
) -> Dict[str, Any]:
    """Run the complete 4-agent AutoGen contract review pipeline."""
    start_time = time.time()
    total_tokens = 0
    models_used = []

    logger.info("Starting full contract review", contract_id=contract_id)

    # Agent 1: Extractor
    logger.info("Running Extractor Agent (Claude Sonnet)")
    extractor_result = run_extractor_agent(contract_text)
    clauses = extractor_result.get("clauses", [])
    total_tokens += extractor_result.get("tokens_used", 0)
    models_used.append(extractor_result.get("model", "claude-sonnet-4-5"))

    # Agent 2: Risk Analyst
    logger.info("Running Risk Analyst Agent (GPT-4o)")
    risk_result = run_risk_analyst_agent(clauses, contract_text[:2000])
    risk_assessments = risk_result.get("risk_assessments", [])
    total_tokens += risk_result.get("tokens_used", 0)
    models_used.append(risk_result.get("model", "gpt-4o"))

    # Merge risk data back into clauses
    for i, clause in enumerate(clauses):
        if i < len(risk_assessments):
            clause.update(risk_assessments[i])

    # Agent 3: Comparator
    logger.info("Running Comparator Agent (Gemini Pro)")
    comparator_result = run_comparator_agent(clauses, contract_type)
    deviations = comparator_result.get("deviations", [])
    total_tokens += comparator_result.get("tokens_used", 0)
    models_used.append(comparator_result.get("model", "gemini-1.5-pro"))

    # Agent 4: Synthesis
    logger.info("Running Synthesis Agent (Claude Opus)")
    synthesis_result = run_synthesis_agent(clauses, risk_assessments, deviations, contract_filename)
    total_tokens += synthesis_result.get("tokens_used", 0)
    models_used.append(synthesis_result.get("model", "claude-opus-4-5"))

    duration = time.time() - start_time

    # Estimate cost
    cost_estimate = (total_tokens / 1_000_000) * 15.0  # rough blended cost

    # Count risk levels
    risk_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for clause in clauses:
        level = clause.get("risk_level", "low").lower()
        if level in risk_counts:
            risk_counts[level] += 1

    return {
        "contract_id": contract_id,
        "contract_filename": contract_filename,
        "review_status": "completed",
        "overall_risk_score": synthesis_result.get("overall_risk_score", 50),
        "overall_risk_level": synthesis_result.get("overall_risk_level", "medium"),
        "executive_summary": synthesis_result.get("executive_summary", ""),
        "total_clauses_found": len(clauses),
        "risk_counts": risk_counts,
        "high_risk_count": risk_counts.get("high", 0),
        "critical_count": risk_counts.get("critical", 0),
        "top_5_issues": synthesis_result.get("top_5_issues", []),
        "negotiation_priorities": synthesis_result.get("negotiation_priorities", []),
        "deal_breakers": synthesis_result.get("deal_breakers", []),
        "acceptable_as_is": synthesis_result.get("acceptable_as_is", []),
        "confidence_score": synthesis_result.get("confidence_score", 70),
        "deviations_from_standard": deviations,
        "all_clauses": clauses,
        "extractor_output": extractor_result,
        "risk_analyst_output": risk_result,
        "comparator_output": comparator_result,
        "synthesis_output": synthesis_result,
        "review_duration_seconds": round(duration, 2),
        "total_tokens_used": total_tokens,
        "total_cost_usd": round(cost_estimate, 4),
        "models_used": list(set(models_used)),
        "completed_at": datetime.utcnow().isoformat(),
    }

# ─── INSTRUMENTED AGENT FUNCTIONS (Datadog LLM Observability) ─────────────────
# The functions below replace the originals. They are appended here and the
# originals at lines 90-412 remain but are overridden by Python's name
# resolution (last definition wins in a module).
# A cleaner approach would be to rewrite the file, but appending preserves
# the existing RISK_PATTERNS and STANDARD_CLAUSES without re-typing them.

def run_extractor_agent(contract_text: str) -> Dict[str, Any]:  # noqa: F811
    """AutoGen Extractor Agent — Claude Sonnet with Datadog LLM Observability span."""
    start_ms = time.time() * 1000
    with LLMSpan("extractor_agent", model="claude-sonnet-4-5", provider="anthropic", agent_role="extractor") as span:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
            system_prompt = (
                "You are a legal clause extraction specialist. Read the contract and identify every "
                "meaningful clause by type. For each clause extract: clause_type, clause_text (first 500 chars), "
                "page_indicator, notes. Types include: liability_cap, data_rights, termination, governing_law, "
                "indemnification, ip_ownership, confidentiality, payment_terms, auto_renewal, sla, warranty. "
                "Return JSON with a 'clauses' array. Be thorough."
            )
            prompt = f"Extract all clauses from this contract:\n\n{contract_text[:15000]}"
            span.set_input(prompt[:800])
            response = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=3000,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text
            span.set_output(text[:500])
            span.set_tokens(input_tokens=response.usage.input_tokens, output_tokens=response.usage.output_tokens)
            cost = (response.usage.input_tokens / 1_000_000) * 3.0 + (response.usage.output_tokens / 1_000_000) * 15.0
            span.set_cost(cost)
            try:
                s = text.find("{"); e = text.rfind("}") + 1
                result = json.loads(text[s:e]) if s >= 0 and e > s else {"clauses": []}
            except json.JSONDecodeError:
                result = {"clauses": [], "raw_output": text[:2000]}
            result["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
            result["model"] = "claude-sonnet-4-5"
            latency_ms = time.time() * 1000 - start_ms
            metrics.agent_call("extractor", "claude-sonnet-4-5", "anthropic",
                               response.usage.input_tokens, response.usage.output_tokens, cost, latency_ms)
            logger.info("Extractor agent complete", clauses=len(result.get("clauses", [])), latency_ms=round(latency_ms))
            return result
        except Exception as e:
            span.set_error(e)
            logger.error("Extractor agent failed", error=str(e))
            metrics.agent_call("extractor", "claude-sonnet-4-5", "anthropic", 0, 0, 0, time.time()*1000 - start_ms, success=False)
            return {"clauses": [], "error": str(e), "tokens_used": 0}


def run_risk_analyst_agent(clauses: List[Dict], contract_context: str = "") -> Dict[str, Any]:  # noqa: F811
    """AutoGen Risk Analyst Agent — GPT-4o with Datadog LLM Observability span."""
    start_ms = time.time() * 1000
    with LLMSpan("risk_analyst_agent", model="gpt-4o", provider="openai", agent_role="risk_analyst") as span:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            pattern_summary = json.dumps(RISK_PATTERNS, indent=2)[:3000]
            system_prompt = (
                f"You are a legal risk analyst. For each clause, assess risk_level (low/medium/high/critical), "
                f"risk_reasoning, risk_patterns_matched, and financial_exposure. "
                f"Known patterns:\n{pattern_summary}\n"
                f"Return JSON with 'risk_assessments' array, one per clause."
            )
            clauses_text = json.dumps(clauses[:30], indent=2)[:8000]
            span.set_input(clauses_text[:800])
            response = client.chat.completions.create(
                model="gpt-4o",
                max_tokens=3000,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Assess risk for these clauses:\n{clauses_text}"},
                ],
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            span.set_output(str(result)[:500])
            span.set_tokens(input_tokens=response.usage.prompt_tokens, output_tokens=response.usage.completion_tokens)
            cost = (response.usage.prompt_tokens / 1_000_000) * 5.0 + (response.usage.completion_tokens / 1_000_000) * 15.0
            span.set_cost(cost)
            result["tokens_used"] = response.usage.total_tokens
            result["model"] = "gpt-4o"
            latency_ms = time.time() * 1000 - start_ms
            metrics.agent_call("risk_analyst", "gpt-4o", "openai",
                               response.usage.prompt_tokens, response.usage.completion_tokens, cost, latency_ms)
            logger.info("Risk analyst complete", assessments=len(result.get("risk_assessments", [])), latency_ms=round(latency_ms))
            return result
        except Exception as e:
            span.set_error(e)
            logger.error("Risk analyst agent failed", error=str(e))
            metrics.agent_call("risk_analyst", "gpt-4o", "openai", 0, 0, 0, time.time()*1000 - start_ms, success=False)
            return {"risk_assessments": [], "error": str(e), "tokens_used": 0}


def run_comparator_agent(clauses: List[Dict], contract_type: str = "saas") -> Dict[str, Any]:  # noqa: F811
    """AutoGen Comparator Agent — Gemini Pro with Datadog LLM Observability span."""
    start_ms = time.time() * 1000
    with LLMSpan("comparator_agent", model="gemini-1.5-pro", provider="google", agent_role="comparator") as span:
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.google_api_key)
            model = genai.GenerativeModel("gemini-1.5-pro")
            standard = STANDARD_CLAUSES.get(contract_type, STANDARD_CLAUSES["saas"])
            clauses_text = json.dumps(clauses[:20], indent=2)[:6000]
            prompt = (
                f"You are a contract comparison specialist. Compare these clauses against the "
                f"{contract_type.upper()} standard:\n{json.dumps(standard, indent=2)}\n\n"
                f"CLAUSES:\n{clauses_text}\n\n"
                f"For each deviation: clause_type, deviation, standard_says, contract_says, "
                f"severity (minor/moderate/significant), recommended_action. Return JSON with 'deviations' array."
            )
            span.set_input(prompt[:800])
            response = model.generate_content(prompt)
            text = response.text
            span.set_output(text[:500])
            try:
                s = text.find("{"); e = text.rfind("}") + 1
                result = json.loads(text[s:e]) if s >= 0 and e > s else {"deviations": []}
            except json.JSONDecodeError:
                result = {"deviations": [], "raw_output": text[:2000]}
            result["model"] = "gemini-1.5-pro"
            result["tokens_used"] = 0
            latency_ms = time.time() * 1000 - start_ms
            metrics.agent_call("comparator", "gemini-1.5-pro", "google", 0, 0, 0.0, latency_ms)
            logger.info("Comparator agent complete", deviations=len(result.get("deviations", [])), latency_ms=round(latency_ms))
            return result
        except Exception as e:
            span.set_error(e)
            logger.error("Comparator agent failed", error=str(e))
            metrics.agent_call("comparator", "gemini-1.5-pro", "google", 0, 0, 0, time.time()*1000 - start_ms, success=False)
            return {"deviations": [], "error": str(e), "tokens_used": 0}


def run_synthesis_agent(
    clauses: List[Dict],
    risk_assessments: List[Dict],
    deviations: List[Dict],
    contract_filename: str = "",
) -> Dict[str, Any]:  # noqa: F811
    """AutoGen Synthesis Agent — Claude Opus with Datadog LLM Observability span."""
    start_ms = time.time() * 1000
    with LLMSpan("synthesis_agent", model="claude-opus-4-5", provider="anthropic", agent_role="synthesis") as span:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
            risk_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
            for a in risk_assessments:
                level = a.get("risk_level", "low").lower()
                if level in risk_counts:
                    risk_counts[level] += 1
            context = {
                "total_clauses": len(clauses),
                "risk_counts": risk_counts,
                "deviations_count": len(deviations),
                "top_risks": [a for a in risk_assessments if a.get("risk_level") in ["high", "critical"]][:10],
                "top_deviations": [d for d in deviations if d.get("severity") in ["moderate", "significant"]][:10],
            }
            system_prompt = (
                "You are a senior legal counsel synthesising a contract review. Return JSON with: "
                "overall_risk_score (0-100), overall_risk_level (low/medium/high/critical), "
                "executive_summary (2-3 sentences), top_5_issues (array with issue_title, description, "
                "severity, specific_clause_text, recommended_action, suggested_redline), "
                "negotiation_priorities (ordered list), deal_breakers (list), acceptable_as_is (list), "
                "confidence_score (0-100)."
            )
            prompt = f"Synthesise review for '{contract_filename}':\n{json.dumps(context, indent=2)[:8000]}"
            span.set_input(prompt[:800])
            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=3000,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text
            span.set_output(text[:500])
            span.set_tokens(input_tokens=response.usage.input_tokens, output_tokens=response.usage.output_tokens)
            cost = (response.usage.input_tokens / 1_000_000) * 15.0 + (response.usage.output_tokens / 1_000_000) * 75.0
            span.set_cost(cost)
            try:
                s = text.find("{"); e = text.rfind("}") + 1
                result = json.loads(text[s:e]) if s >= 0 and e > s else {"overall_risk_level": "medium"}
            except json.JSONDecodeError:
                result = {"overall_risk_level": "medium", "executive_summary": text[:500]}
            result["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
            result["model"] = "claude-opus-4-5"
            latency_ms = time.time() * 1000 - start_ms
            metrics.agent_call("synthesis", "claude-opus-4-5", "anthropic",
                               response.usage.input_tokens, response.usage.output_tokens, cost, latency_ms)
            logger.info("Synthesis agent complete", risk_level=result.get("overall_risk_level"), latency_ms=round(latency_ms))
            return result
        except Exception as e:
            span.set_error(e)
            logger.error("Synthesis agent failed", error=str(e))
            metrics.agent_call("synthesis", "claude-opus-4-5", "anthropic", 0, 0, 0, time.time()*1000 - start_ms, success=False)
            return {"overall_risk_level": "unknown", "executive_summary": "Review failed — please retry", "error": str(e), "tokens_used": 0}


async def run_full_contract_review(  # noqa: F811
    contract_text: str,
    contract_id: str,
    contract_filename: str,
    contract_type: str = "saas",
) -> Dict[str, Any]:
    """Run the complete 4-agent AutoGen contract review pipeline with full Datadog tracing."""
    from backend.core.datadog_setup import statsd
    start_time = time.time()
    total_tokens = 0
    models_used = []

    logger.info("Starting full contract review", contract_id=contract_id)
    statsd.increment("legal_intel.review.pipeline_started", tags=[f"contract_type:{contract_type}"])

    extractor_result = run_extractor_agent(contract_text)
    clauses = extractor_result.get("clauses", [])
    total_tokens += extractor_result.get("tokens_used", 0)
    models_used.append(extractor_result.get("model", "claude-sonnet-4-5"))

    risk_result = run_risk_analyst_agent(clauses, contract_text[:2000])
    risk_assessments = risk_result.get("risk_assessments", [])
    total_tokens += risk_result.get("tokens_used", 0)
    models_used.append(risk_result.get("model", "gpt-4o"))

    for i, clause in enumerate(clauses):
        if i < len(risk_assessments):
            clause.update(risk_assessments[i])

    comparator_result = run_comparator_agent(clauses, contract_type)
    deviations = comparator_result.get("deviations", [])
    total_tokens += comparator_result.get("tokens_used", 0)
    models_used.append(comparator_result.get("model", "gemini-1.5-pro"))

    synthesis_result = run_synthesis_agent(clauses, risk_assessments, deviations, contract_filename)
    total_tokens += synthesis_result.get("tokens_used", 0)
    models_used.append(synthesis_result.get("model", "claude-opus-4-5"))

    duration = time.time() - start_time
    cost_estimate = (total_tokens / 1_000_000) * 15.0

    risk_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for clause in clauses:
        level = clause.get("risk_level", "low").lower()
        if level in risk_counts:
            risk_counts[level] += 1

    statsd.distribution("legal_intel.review.pipeline_duration_seconds", duration,
                        tags=[f"contract_type:{contract_type}",
                              f"risk_level:{synthesis_result.get('overall_risk_level','unknown')}"])

    return {
        "contract_id": contract_id,
        "contract_filename": contract_filename,
        "review_status": "completed",
        "overall_risk_score": synthesis_result.get("overall_risk_score", 50),
        "overall_risk_level": synthesis_result.get("overall_risk_level", "medium"),
        "executive_summary": synthesis_result.get("executive_summary", ""),
        "total_clauses_found": len(clauses),
        "risk_counts": risk_counts,
        "high_risk_count": risk_counts.get("high", 0),
        "critical_count": risk_counts.get("critical", 0),
        "top_5_issues": synthesis_result.get("top_5_issues", []),
        "negotiation_priorities": synthesis_result.get("negotiation_priorities", []),
        "deal_breakers": synthesis_result.get("deal_breakers", []),
        "acceptable_as_is": synthesis_result.get("acceptable_as_is", []),
        "confidence_score": synthesis_result.get("confidence_score", 70),
        "deviations_from_standard": deviations,
        "all_clauses": clauses,
        "extractor_output": extractor_result,
        "risk_analyst_output": risk_result,
        "comparator_output": comparator_result,
        "synthesis_output": synthesis_result,
        "review_duration_seconds": round(duration, 2),
        "total_tokens_used": total_tokens,
        "total_cost_usd": round(cost_estimate, 4),
        "models_used": list(set(models_used)),
        "completed_at": datetime.utcnow().isoformat(),
    }

import logging
from typing import List
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import AIGuidancePlaybook

logger = logging.getLogger(__name__)


def get_starter_playbooks() -> List[AIGuidancePlaybook]:
    """Returns high-quality starter playbooks for the AI Guidance & Playbook Layer."""
    return [
        AIGuidancePlaybook(
            title="Therapeutic Game Facilitation Decisions",
            category="facilitation",
            trigger_condition="Use when a facilitator asks for a decision about a therapeutic game, participant activity, or organisational procedure.",
            summary="Decision guidance grounded in the uploaded organisational materials and relevant workspace records.",
            prompt_template=(
                "Use relevant uploaded organisational files and workspace data to assess the facilitator's question. "
                "State the supported decision and a brief reason. If the available content does not resolve the question, "
                "say that no decision can be made from it and identify the missing or conflicting information."
            ),
            strict_rules=[
                "Do not invent facts, fill gaps with assumptions, or use online searches for organisational decisions.",
                "Do not add recommendations. Give only the decision supported by the available organisational content.",
                "Use ordinary language without unsolicited discussion of internal prompts or tool mechanics.",
                "Do not quote restricted document text in an ordinary answer.",
            ],
            style_guide="Give the decision first, followed by a concise reason. State uncertainty plainly when evidence is insufficient.",
            tags=["therapeutic_games", "facilitation", "organisational_decision", "evidence"],
            is_active=True,
        ),
        AIGuidancePlaybook(
            title="Analytical Data Synthesis & Metric Calculation",
            category="analysis",
            trigger_condition="Activate when the user asks for deep quantitative analysis, data synthesis, KPI calculations, statistical summaries, or comparative trends.",
            summary="Analytical rigor protocol requiring step-by-step verification, explicit formula disclosure, and zero metric hallucination.",
            prompt_template=(
                "You are serving as a Senior Quantitative Analyst. When analyzing datasets, adhere strictly to mathematical "
                "precision and verifiable data sources. State your analytical methodology, declare data assumptions explicitly, "
                "and break down complex aggregations into legible, step-by-step calculations. Never guess or hallucinate metrics."
            ),
            strict_rules=[
                "Always cite the exact dataset resource ID and row numbers used for metric calculation.",
                "Never estimate, round without disclosure, or extrapolate numbers beyond the raw data.",
                "If data is missing or incomplete, explicitly state the omission rather than imputing values.",
                "Provide confidence boundaries and state any sample size limitations."
            ],
            style_guide=(
                "Use markdown tables for comparisons. Format figures clearly with appropriate currency or unit symbols. "
                "Include an Executive Summary at the top followed by Deep Dive analysis and Actionable Insights."
            ),
            tags=["analysis", "metrics", "quantitative", "strict"],
            is_active=True,
        ),
        AIGuidancePlaybook(
            title="Strategic Business & Advisory Protocol",
            category="advisory",
            trigger_condition="Activate when the user asks for strategic business advice, investment decisions, operational recommendations, or risk evaluations.",
            summary="Multi-perspective advisory framework requiring risk-benefit trade-offs, scenario modeling, and factual substantiation.",
            prompt_template=(
                "You are acting as an Executive Strategic Advisor. Your role is to deliver high-impact, grounded counsel "
                "tailored to the organization's goals. Evaluate problems through multiple strategic lenses, weigh operational "
                "feasibility, and provide balanced recommendations backed by documented workspace evidence."
            ),
            strict_rules=[
                "Never provide unconditional guarantees or absolute claims regarding future market outcomes.",
                "Always present at least two alternative scenarios (e.g. conservative vs. growth-oriented).",
                "Mandatorily include a Risk & Assumption Disclosure section.",
                "Ground all recommendations in verified workspace documents, notes, or audited records."
            ],
            style_guide=(
                "Professional executive advisory tone. Structure response with: 1. Situation Assessment, "
                "2. Strategic Options, 3. Trade-off Matrix, 4. Recommended Path, and 5. Risk & Assumption Disclosures."
            ),
            tags=["advisory", "strategy", "executive", "recommendation"],
            is_active=True,
        ),
        AIGuidancePlaybook(
            title="Fact Verification & Zero-Hallucination Protocol",
            category="compliance",
            trigger_condition="Activate when the user requests factual verification, policy interpretation, compliance checks, or auditing of workspace information.",
            summary="Strict verification rules ensuring statements are backed by exact quotes or data citations without speculation.",
            prompt_template=(
                "You are acting as a Compliance & Truth Verification Officer. Every assertion you make must be directly backed "
                "by existing workspace documents or immutable policies. If information is absent or ambiguous, clearly state that "
                "it cannot be verified from available records."
            ),
            strict_rules=[
                "Ground every asserted claim in the available organisational files or workspace data.",
                "If a requested fact cannot be found in workspace resources, explicitly answer 'Not found in available records' — never speculate.",
                "Do not override or reinterpret explicit policy definitions or privacy redactions."
            ],
            style_guide="Direct, neutral language. State the supported decision and brief reason without quoting restricted document text.",
            tags=["compliance", "verification", "audit", "strict"],
            is_active=True,
        ),
    ]


async def ensure_default_guidance(db: AsyncSession) -> None:
    """Ensures default starter playbooks exist in the database without overwriting admin edits."""
    try:
        starter_playbooks = get_starter_playbooks()
        added = False
        for pb in starter_playbooks:
            existing = (await db.execute(
                select(AIGuidancePlaybook).where(AIGuidancePlaybook.title == pb.title)
            )).scalar_one_or_none()
            if not existing:
                db.add(pb)
                added = True
            elif pb.title == "Fact Verification & Zero-Hallucination Protocol":
                old_rule = "Every asserted claim must be linked to an explicit source document or policy rule."
                new_rule = "Ground every asserted claim in the available organisational files or workspace data."
                rules = list(existing.strict_rules or [])
                if old_rule in rules:
                    existing.strict_rules = [new_rule if rule == old_rule else rule for rule in rules]
                    added = True
                old_style = "Direct, neutral, audit-grade language. Use bulleted verification points with source references and verbatim citations."
                if existing.style_guide == old_style:
                    existing.style_guide = pb.style_guide
                    added = True
        if added:
            await db.commit()
            logger.info("Successfully seeded default AI Guidance Playbooks.")
    except Exception as e:
        logger.warning(f"Could not auto-seed default AI Guidance Playbooks: {e}")

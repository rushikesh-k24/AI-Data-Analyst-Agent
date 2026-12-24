"""
Dashboard AI Engine

This module is the central intelligence layer
of the AI Data Analyst Agent.

Responsibilities

• Detect business domain
• Validate detected KPIs
• Recommend KPI cards
• Recommend dashboard charts
• Recommend slicers & filters
• Recommend drill-down hierarchy
• Prepare LLM context
• Generate dashboard configuration

This module DOES NOT build charts.

It only decides WHAT should be built.
"""

from __future__ import annotations

from typing import Any

from enum import Enum

import pandas as pd

from pydantic import BaseModel, Field

class AIReasoningMode(str, Enum):
    RULE_BASED = "rule_based"
    HYBRID = "hybrid"
    LLM = "llm"


class DashboardAIResult(BaseModel):

    domain: str

    confidence: float

    primary_measure: str | None = None

    primary_dimension: str | None = None

    primary_date: str | None = None

    kpi_cards: list[str] = []

    recommended_charts: list[dict[str, Any]] = []

    recommended_filters: list[str] = []

    drill_hierarchy: list[str] = []

    llm_context: dict[str, Any] = {}

    dashboard_type: str = "general"

    reasoning: list[str] = []

    domain_scores: dict[str, float] = {}

    reasoning_mode: AIReasoningMode = AIReasoningMode.HYBRID

    llm_required: bool = False

    llm_prompt: str = ""


def analyze_dashboard(
    dataframe: pd.DataFrame,
    column_metadata: dict[str, dict[str, Any]],
    kpi_metadata: dict[str, Any],
) -> DashboardAIResult:
    """
    Analyze the cleaned dataset and build the
    dashboard intelligence metadata.
    """

    domain_scores = {
        "sales": 0.0,
        "finance": 0.0,
        "hr": 0.0,
        "marketing": 0.0,
        "healthcare": 0.0,
        "general": 0.0,
    }

    for column, metadata in column_metadata.items():

        semantic = metadata.get("semantic_type", "UNKNOWN")
        name = column.lower()

        if semantic == "CURRENCY":
            domain_scores["sales"] += 10
            domain_scores["finance"] += 10

        if semantic == "DATETIME":
            domain_scores["sales"] += 3
            domain_scores["marketing"] += 2
            domain_scores["hr"] += 2

        if semantic == "LOCATION":
            domain_scores["sales"] += 4
            domain_scores["marketing"] += 3

        if "employee" in name or "department" in name:
            domain_scores["hr"] += 20

        if "sales" in name or "profit" in name:
            domain_scores["sales"] += 20

        if "campaign" in name or "conversion" in name:
            domain_scores["marketing"] += 20

        if "patient" in name or "doctor" in name:
            domain_scores["healthcare"] += 20

        if "expense" in name or "budget" in name:
            domain_scores["finance"] += 20

    best_domain = max(domain_scores, key=domain_scores.get)
    best_score = domain_scores[best_domain]

    confidence = min(best_score, 100.0)

    llm_prompt = f"""
You are an expert Business Intelligence Analyst.

Dataset domain candidate: {best_domain}
Confidence: {confidence:.2f}

Primary Measure: {kpi_metadata.get('primary_measure')}
Primary Dimension: {kpi_metadata.get('primary_dimension')}
Primary Date: {kpi_metadata.get('primary_date')}

Semantic Metadata:
{column_metadata}

Tasks:
1. Validate the detected business domain.
2. Suggest the best KPI cards.
3. Suggest the best dashboard charts.
4. Suggest slicers and filters.
5. Suggest drill-down hierarchy.
6. Suggest business insights.
Return ONLY valid JSON.
"""

    llm_required = confidence < 80


    return DashboardAIResult(
        domain=best_domain,
        confidence=confidence,
        primary_measure=kpi_metadata.get("primary_measure"),
        primary_dimension=kpi_metadata.get("primary_dimension"),
        primary_date=kpi_metadata.get("primary_date"),
        dashboard_type=best_domain,
        domain_scores=domain_scores,
        reasoning=[
            "Business domain inferred from semantic metadata.",
            "Primary KPI candidates inherited from KPI engine.",
        ],
        reasoning_mode=AIReasoningMode.HYBRID,
        llm_required=llm_required,
        llm_prompt=llm_prompt,
    )

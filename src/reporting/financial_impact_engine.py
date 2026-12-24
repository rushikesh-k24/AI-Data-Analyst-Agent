"""
Financial Impact and What-if Scenario Engine.

Calculates hypothetical business improvement
scenarios using observed analytical evidence.

All financial calculations are deterministic.
No business-specific recommendations are hardcoded.

Scenarios are hypothetical, not forecasts.
"""

from __future__ import annotations

import math
from typing import Any


# ==========================================
# CONFIGURATION
# ==========================================

DEFAULT_IMPROVEMENT_PERCENTAGES = [
    1,
    3,
    5,
    10,
    20,
]

MAX_FINANCIAL_OPPORTUNITIES = 5


# ==========================================
# NUMERICAL SAFETY
# ==========================================

def safe_number(value):

    if value is None:
        return None

    try:

        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (TypeError, ValueError):

        return None


def rounded(value):

    number = safe_number(value)

    if number is None:
        return None

    return round(number, 4)


# ==========================================
# IMPROVEMENT SCENARIO CALCULATION
# ==========================================

def calculate_improvement_scenarios(
    segment_total: float,
    overall_total: float,
    improvement_percentages: list[float] | None = None,
) -> list[dict[str, Any]]:

    segment_total = safe_number(segment_total)

    overall_total = safe_number(overall_total)

    if (
        segment_total is None
        or overall_total is None
        or segment_total <= 0
        or overall_total <= 0
        or segment_total > overall_total
    ):

        return []

    if improvement_percentages is None:

        improvement_percentages = (
            DEFAULT_IMPROVEMENT_PERCENTAGES
        )

    scenarios = []

    for percentage in improvement_percentages:

        percentage = safe_number(percentage)

        if percentage is None or percentage <= 0:
            continue

        additional_value = (
            segment_total * percentage / 100
        )

        revised_segment_total = (
            segment_total + additional_value
        )

        revised_overall_total = (
            overall_total + additional_value
        )

        overall_growth_percentage = (
            additional_value / overall_total * 100
        )

        scenarios.append({

            "assumed_improvement_percentage": (
                rounded(percentage)
            ),

            "additional_value": rounded(
                additional_value
            ),

            "revised_segment_total": rounded(
                revised_segment_total
            ),

            "revised_overall_total": rounded(
                revised_overall_total
            ),

            "overall_growth_percentage": rounded(
                overall_growth_percentage
            ),

        })

    return scenarios


# ==========================================
# INTERNAL BENCHMARK SCENARIOS
# ==========================================

def calculate_benchmark_scenario(
    segment_average: float,
    benchmark_average: float,
    record_count: int,
    overall_total: float,
) -> dict[str, Any] | None:

    segment_average = safe_number(
        segment_average
    )

    benchmark_average = safe_number(
        benchmark_average
    )

    overall_total = safe_number(
        overall_total
    )

    record_count = safe_number(
        record_count
    )

    if (
        segment_average is None
        or benchmark_average is None
        or overall_total is None
        or record_count is None
        or record_count <= 0
        or not record_count.is_integer()
        or overall_total <= 0
        or segment_average <= 0
        or benchmark_average <= segment_average
    ):

        return None

    average_gap = (
        benchmark_average - segment_average
    )

    additional_value = (
        average_gap * record_count
    )

    revised_overall_total = (
        overall_total + additional_value
    )

    required_improvement_percentage = (
        average_gap / segment_average * 100
    )

    overall_growth_percentage = (
        additional_value / overall_total * 100
    )

    return {

        "current_average": rounded(
            segment_average
        ),

        "benchmark_average": rounded(
            benchmark_average
        ),

        "record_count": int(record_count),

        "average_gap": rounded(
            average_gap
        ),

        "required_improvement_percentage": rounded(
            required_improvement_percentage
        ),

        "hypothetical_additional_value": rounded(
            additional_value
        ),

        "hypothetical_revised_overall_total": rounded(
            revised_overall_total
        ),

        "hypothetical_overall_growth_percentage": rounded(
            overall_growth_percentage
        ),

        "benchmark_type": (
            "Observed internal average"
        ),

        "assumption": (
            "The segment reaches the observed "
            "overall average while record count "
            "and other segments remain unchanged."
        ),

        "limitation": (
            "The benchmark is not necessarily "
            "an achievable business target."
        ),

    }


# ==========================================
# FINANCIAL IMPACT EVIDENCE
# ==========================================

def build_financial_impact_evidence(
    opportunity_evidence: list[dict[str, Any]],
) -> list[dict[str, Any]]:

    """
    Convert business opportunity evidence into
    hypothetical improvement scenarios.
    """

    financial_evidence = []

    for opportunity in opportunity_evidence:

        if opportunity.get("error"):
            continue

        # Only additive measures are eligible.
        # Prices, percentages and averages must
        # not be treated as total revenue.

        if not opportunity.get(
            "additive_measure_candidate",
            False,
        ):

            continue

        overall_total = safe_number(
            opportunity.get("overall_total")
        )

        if overall_total is None or overall_total <= 0:
            continue

        segment = opportunity.get(
            "lowest_average_segment",
            {},
        )

        if not segment:
            continue

        segment_total = safe_number(
            segment.get("total_value")
        )

        segment_average = safe_number(
            segment.get("average_value")
        )

        overall_average = safe_number(
            opportunity.get("overall_average")
        )

        record_count = segment.get(
            "record_count",
            0,
        )

        if (
            segment_total is None
            or segment_total <= 0
            or segment_total > overall_total
            or segment_average is None
            or overall_average is None
            or segment_average >= overall_average
        ):

            continue

        scenarios = calculate_improvement_scenarios(

            segment_total=segment_total,

            overall_total=overall_total,

        )

        if not scenarios:
            continue

        benchmark_scenario = (
            calculate_benchmark_scenario(

                segment_average=segment_average,

                benchmark_average=overall_average,

                record_count=record_count,

                overall_total=overall_total,

            )
        )

        financial_evidence.append({

            "source_opportunity_id": (
                opportunity.get("evidence_id")
            ),

            "dimension": opportunity.get(
                "dimension"
            ),

            "measure": opportunity.get(
                "measure"
            ),

            "target_segment": segment.get(
                "segment"
            ),

            "current_segment_total": rounded(
                segment_total
            ),

            "current_overall_total": rounded(
                overall_total
            ),

            "current_segment_average": rounded(
                segment_average
            ),

            "overall_average": rounded(
                overall_average
            ),

            "segment_record_count": record_count,

            "current_contribution_percentage": rounded(
                segment.get(
                    "contribution_percentage"
                )
            ),

            "performance_gap_percentage": rounded(
                opportunity.get(
                    "average_gap_percentage"
                )
            ),

            "improvement_scenarios": scenarios,

            "internal_benchmark_scenario": (
                benchmark_scenario
            ),

            "analytical_relevance_score": rounded(
                opportunity.get(
                    "analytical_relevance_score",
                    0,
                )
            ),

            "scenario_type": (
                "Hypothetical sensitivity analysis"
            ),

            "assumptions": [

                "Improvement percentages are "
                "illustrative assumptions.",

                "Other business segments remain "
                "unchanged.",

                "Scenarios represent independent "
                "alternatives and must not be added.",

                "The analysis applies to the "
                "observed dataset scope.",

                "Implementation costs, margins and "
                "market constraints are not included.",

            ],

            "interpretation_limitations": [

                "These calculations are not forecasts.",

                "Actual improvements may differ.",

                "Lower segment averages do not "
                "automatically indicate inefficiency.",

                "Additional revenue does not "
                "necessarily mean additional profit.",

                "Business feasibility must be "
                "evaluated before implementation.",

                "The measure must be confirmed as "
                "financial before describing its "
                "values as revenue or savings.",

            ],

        })

    # Prioritize analytically relevant opportunities.

    financial_evidence.sort(

        key=lambda item: (
            item["analytical_relevance_score"]
            or 0
        ),

        reverse=True,

    )

    financial_evidence = financial_evidence[
        :MAX_FINANCIAL_OPPORTUNITIES
    ]

    # Assign unique evidence identifiers.

    for index, item in enumerate(
        financial_evidence,
        start=1,
    ):

        item["evidence_id"] = f"FIN_{index}"

    return financial_evidence

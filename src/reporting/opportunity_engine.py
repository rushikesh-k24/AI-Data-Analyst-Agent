"""
Business Opportunity Intelligence Engine.

Calculates segment-level performance evidence
for AI-generated business recommendations.

Features:
- Dynamic segment analysis
- Performance comparison
- Contribution analysis
- Internal benchmarking
- Performance gap identification
- Concentration analysis

No business-specific recommendations are hardcoded.
"""

from __future__ import annotations

import math
from typing import Any

import pandas as pd


# ==========================================
# CONFIGURATION
# ==========================================

MAX_DIMENSIONS = 6

MAX_MEASURES = 6

MAX_OPPORTUNITIES = 12

MAX_SEGMENTS = 100

MIN_SEGMENT_RECORDS = 5

TOP_SEGMENTS = 3


# ==========================================
# JSON-SAFE NUMERICAL VALUES
# ==========================================

def safe_number(value):

    if value is None or pd.isna(value):
        return None

    try:

        number = float(value)

        if not math.isfinite(number):
            return None

        return round(number, 4)

    except (TypeError, ValueError):

        return None


# ==========================================
# DIMENSION SELECTION
# ==========================================

def select_dimensions(
    dataframe: pd.DataFrame,
    dataset_profile: dict,
) -> list[str]:

    candidates = dataset_profile.get(
        "candidate_dimensions", []
    )

    excluded = set(
        dataset_profile.get(
            "constant_columns", []
        )
    )

    excluded.update(
        dataset_profile.get(
            "empty_columns", []
        )
    )

    excluded.update(
        dataset_profile.get(
            "boolean_columns", []
        )
    )

    dimensions = []

    for column in dict.fromkeys(candidates):

        if column not in dataframe.columns:
            continue

        if column in excluded:
            continue

        unique_count = dataframe[column].nunique()

        if unique_count < 2:
            continue

        if unique_count > MAX_SEGMENTS:
            continue

        dimensions.append(column)

    return dimensions[:MAX_DIMENSIONS]


# ==========================================
# MEASURE SELECTION
# ==========================================

def select_measures(
    dataframe: pd.DataFrame,
    dataset_profile: dict,
) -> list[str]:

    candidates = dataset_profile.get(
        "candidate_measures", []
    )

    measures = []

    for column in dict.fromkeys(candidates):

        if column not in dataframe.columns:
            continue

        original = dataframe[column]

        numeric = pd.to_numeric(
            original,
            errors="coerce",
        )

        invalid = (
            original.notna()
            & numeric.isna()
        )

        if invalid.any():
            continue

        numeric = numeric.replace(
            [float("inf"), float("-inf")],
            float("nan"),
        ).dropna()

        if numeric.empty:
            continue

        if numeric.nunique() <= 1:
            continue

        measures.append(column)

    return measures[:MAX_MEASURES]


# ==========================================
# ADDITIVE MEASURE IDENTIFICATION
# ==========================================

def select_additive_measures(
    blueprint,
    measures: list[str],
) -> set[str]:

    """
    Identify measures that the validated AI
    dashboard blueprint treats as additive.

    A sum instruction is a candidate signal,
    not proof of business-level additivity.
    """

    additive = set()

    for kpi in getattr(
        blueprint,
        "kpi_cards",
        [],
    ):

        if (
            kpi.aggregation == "sum"
            and kpi.calculation_type == "basic"
            and kpi.column in measures
        ):

            additive.add(kpi.column)

    for chart in getattr(
        blueprint,
        "charts",
        [],
    ):

        if (
            chart.aggregation == "sum"
            and chart.y_axis in measures
        ):

            additive.add(chart.y_axis)

    return additive


# ==========================================
# SEGMENT PERFORMANCE ANALYSIS
# ==========================================

def analyze_segment_performance(
    dataframe: pd.DataFrame,
    dimension: str,
    measure: str,
    additive: bool = False,
) -> dict[str, Any] | None:

    """
    Calculate performance evidence for one
    dimension and one numerical measure.
    """

    working = dataframe[
        [dimension, measure]
    ].copy()

    working[measure] = pd.to_numeric(
        working[measure],
        errors="coerce",
    )

    working[measure] = working[
        measure
    ].replace(
        [float("inf"), float("-inf")],
        float("nan"),
    )

    working = working.dropna(
        subset=[dimension, measure]
    )

    if working.empty:
        return None

    # Calculate segment-level metrics.

    grouped = (

        working.groupby(
            dimension,
            observed=True,
        )[measure]

        .agg(
            record_count="count",
            total_value="sum",
            average_value="mean",
            median_value="median",
            minimum_value="min",
            maximum_value="max",
        )

        .reset_index()

    )

    if len(grouped) < 2:
        return None

    total_records = len(working)

    overall_average = working[
        measure
    ].mean()

    overall_total = working[
        measure
    ].sum()

    # Only sufficiently represented segments
    # are eligible for benchmark comparisons.

    eligible = grouped[

        grouped["record_count"]
        >= MIN_SEGMENT_RECORDS

    ].copy()

    if len(eligible) < 2:
        return None

    ranked_average = eligible.sort_values(
        "average_value",
        ascending=False,
    )

    highest_average = ranked_average.iloc[0]

    lowest_average = ranked_average.iloc[-1]

    average_gap = (

        highest_average["average_value"]

        - lowest_average["average_value"]

    )

    average_gap_percentage = (

        average_gap
        / highest_average["average_value"]
        * 100

        if highest_average["average_value"] > 0
        and lowest_average["average_value"] >= 0

        else None

    )

    # ======================================
    # INDIVIDUAL SEGMENT SUMMARY
    # ======================================

    def summarize_segment(row):

        result = {

            "segment": str(
                row[dimension]
            ),

            "record_count": int(
                row["record_count"]
            ),

            "record_share_percentage": safe_number(

                row["record_count"]
                / total_records
                * 100

            ),

            "average_value": safe_number(
                row["average_value"]
            ),

            "median_value": safe_number(
                row["median_value"]
            ),

            "difference_from_overall_average": (
                safe_number(

                    row["average_value"]
                    - overall_average

                )
            ),

        }

        if additive:

            result["total_value"] = safe_number(
                row["total_value"]
            )

            if (
                overall_total > 0
                and working[measure].ge(0).all()
            ):

                result[
                    "contribution_percentage"
                ] = safe_number(

                    row["total_value"]
                    / overall_total
                    * 100

                )

        return result

    # ======================================
    # COMPLETE OPPORTUNITY EVIDENCE
    # ======================================

    result = {

        "dimension": dimension,

        "measure": measure,

        "segment_count": len(grouped),

        "eligible_segment_count": len(eligible),

        "analyzed_records": total_records,

        "excluded_records": (
            len(dataframe) - total_records
        ),

        "minimum_segment_records": (
            MIN_SEGMENT_RECORDS
        ),

        "overall_average": safe_number(
            overall_average
        ),

        "additive_measure_candidate": additive,

        "highest_average_segment": (
            summarize_segment(
                highest_average
            )
        ),

        "lowest_average_segment": (
            summarize_segment(
                lowest_average
            )
        ),

        "average_per_record_gap": safe_number(
            average_gap
        ),

        "average_gap_percentage": safe_number(
            average_gap_percentage
        ),

        "highest_average_segments": [

            summarize_segment(row)

            for _, row in ranked_average.head(
                TOP_SEGMENTS
            ).iterrows()

        ],

        "lowest_average_segments": [

            summarize_segment(row)

            for _, row in ranked_average.tail(
                TOP_SEGMENTS
            ).iloc[::-1].iterrows()

        ],

        "below_overall_average_segments": int(

            (
                eligible["average_value"]
                < overall_average
            ).sum()

        ),

        "benchmark_type": (
            "Observed internal segment comparison"
        ),

        "interpretation_limitations": [

            "Lower observed performance does not "
            "automatically indicate inefficiency.",

            "Differences may reflect segment size, "
            "customer mix, product mix or other factors.",

            "The highest observed average is not "
            "necessarily an achievable target.",

            "Average values are calculated per valid "
            "dataset record, not necessarily per customer "
            "or transaction.",

            "Metric direction and business meaning "
            "must be considered before recommending action.",

        ],

    }

    # ======================================
    # ADDITIVE CONTRIBUTION ANALYSIS
    # ======================================

    if additive:

        ranked_total = grouped.sort_values(
            "total_value",
            ascending=False,
        )

        result["overall_total"] = safe_number(
            overall_total
        )

        result["highest_total_segments"] = [

            summarize_segment(row)

            for _, row in ranked_total.head(
                TOP_SEGMENTS
            ).iterrows()

        ]

        result["lowest_total_segments"] = [

            summarize_segment(row)

            for _, row in ranked_total.tail(
                TOP_SEGMENTS
            ).iloc[::-1].iterrows()

        ]

        if (
            overall_total > 0
            and working[measure].ge(0).all()
        ):

            result[
                "largest_segment_contribution_percentage"
            ] = safe_number(

                ranked_total.iloc[0]["total_value"]
                / overall_total
                * 100

            )

            result[
                "top_three_contribution_percentage"
            ] = safe_number(

                ranked_total.head(3)["total_value"].sum()
                / overall_total
                * 100

            )

    return result


# ==========================================
# OPPORTUNITY PRIORITIZATION
# ==========================================

def calculate_opportunity_score(
    opportunity: dict[str, Any],
) -> float:

    """
    Rank evidence by analytical relevance.

    This is an evidence-selection heuristic,
    not a prediction of business impact.
    """

    gap = opportunity.get(
        "average_gap_percentage"
    )

    score = min(
        max(gap or 0, 0),
        100,
    )

    if opportunity.get(
        "additive_measure_candidate"
    ):

        score += 20

    concentration = opportunity.get(
        "largest_segment_contribution_percentage"
    )

    if concentration is not None:

        score += concentration * 0.25

    return round(score, 4)


# ==========================================
# COMPLETE BUSINESS OPPORTUNITY ENGINE
# ==========================================

def build_business_opportunity_evidence(
    dataframe: pd.DataFrame,
    blueprint,
    dataset_profile: dict,
) -> list[dict[str, Any]]:

    """
    Generate dataset-driven business
    opportunity evidence for the AI agent.
    """

    dimensions = select_dimensions(
        dataframe,
        dataset_profile,
    )

    measures = select_measures(
        dataframe,
        dataset_profile,
    )

    additive_measures = select_additive_measures(
        blueprint,
        measures,
    )

    opportunities = []

    for dimension in dimensions:

        for measure in measures:

            if dimension == measure:
                continue

            opportunity = analyze_segment_performance(

                dataframe=dataframe,

                dimension=dimension,

                measure=measure,

                additive=(
                    measure in additive_measures
                ),

            )

            if opportunity is None:
                continue

            opportunity[
                "analytical_relevance_score"
            ] = calculate_opportunity_score(
                opportunity
            )

            opportunities.append(
                opportunity
            )

    # Prioritize the most relevant evidence.

    opportunities.sort(

        key=lambda item: item[
            "analytical_relevance_score"
        ],

        reverse=True,

    )

    # Limit context size for the local LLM.

    opportunities = opportunities[
        :MAX_OPPORTUNITIES
    ]

    for index, opportunity in enumerate(
        opportunities,
        start=1,
    ):

        opportunity["evidence_id"] = (
            f"OPP_{index}"
        )

    return opportunities

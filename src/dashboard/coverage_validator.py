"""
Analytical Coverage Validator.

Evaluates whether AI-generated dashboards
cover meaningful analytical opportunities.
"""

from __future__ import annotations

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)


def validate_analytical_coverage(
    blueprint: DashboardBlueprint,
    dataset_profile: dict,
) -> list[str]:

    feedback = []

    opportunities = dataset_profile.get(
        "analytical_opportunities", {}
    )

    measures = dataset_profile.get(
        "candidate_measures", []
    )

    dimensions = dataset_profile.get(
        "candidate_dimensions", []
    )

    temporal_columns = opportunities.get(
        "available_temporal_columns", []
    )

    chart_types = {
        chart.chart_type
        for chart in blueprint.charts
    }

    # =====================================
    # KPI COVERAGE
    # =====================================

    if len(measures) >= 3:

        if len(blueprint.kpi_cards) < 3:

            feedback.append(
                "The dataset contains multiple useful "
                "numerical measures. Generate at least "
                "three distinct and meaningful KPIs."
            )

    elif len(measures) >= 2:

        if len(blueprint.kpi_cards) < 2:

            feedback.append(
                "Generate additional meaningful KPIs "
                "using the available numerical measures."
            )

    # =====================================
    # TEMPORAL COVERAGE
    # =====================================

    if opportunities.get("temporal_analysis"):

        has_temporal_chart = any(
            chart.chart_type == "line"
            and chart.x_axis in temporal_columns
            and chart.y_axis in measures
            for chart in blueprint.charts
        )

        if not has_temporal_chart:

            feedback.append(
                "Temporal analysis is available. "
                "Include a meaningful time-series line "
                "chart using a valid datetime column "
                "and numerical measure."
            )

    # =====================================
    # DISTRIBUTION COVERAGE
    # =====================================

    if opportunities.get("distribution_analysis"):

        if "histogram" not in chart_types:

            feedback.append(
                "Consider a histogram using a meaningful "
                "numerical measure to explain its distribution."
            )

    # =====================================
    # COMPARATIVE COVERAGE
    # =====================================

    if opportunities.get("comparative_analysis"):

        has_comparison = any(
            chart.chart_type in {
                "bar", "horizontal_bar"
            }
            and chart.x_axis in dimensions
            and chart.y_axis in measures
            and chart.aggregation is not None
            for chart in blueprint.charts
        )

        if not has_comparison:

            feedback.append(
                "Comparative analysis is available. "
                "Include a meaningful grouped comparison "
                "between a dimension and a numerical measure."
            )

    # =====================================
    # RELATIONSHIP COVERAGE
    # =====================================

    if opportunities.get("relationship_analysis"):

        has_relationship = any(
            chart.chart_type == "scatter"
            and chart.x_axis in measures
            and chart.y_axis in measures
            and chart.x_axis != chart.y_axis
            for chart in blueprint.charts
        )

        if not has_relationship:

            feedback.append(
                "Consider a scatter chart to explore "
                "relationships between distinct numerical "
                "measures where analytically meaningful."
            )

    # =====================================
    # COMPOSITION COVERAGE
    # =====================================

    if not opportunities.get(
        "composition_analysis", False
    ):

        if chart_types.intersection(
            {"pie", "treemap"}
        ):

            feedback.append(
                "Composition analysis is not supported "
                "by this dataset. Remove pie and treemap "
                "visualizations."
            )

    return feedback

"""
Deterministic Dashboard Blueprint Validator.

Validates AI-generated analytical instructions
against the actual dataset profile.
"""

from __future__ import annotations

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)


def validate_blueprint(
    blueprint: DashboardBlueprint,
    dataset_profile: dict,
) -> list[str]:

    errors = []

    profiles = dataset_profile.get(
        "column_profiles", {}
    )

    columns = set(profiles.keys())

    numeric_aggregations = {
        "sum", "mean", "median",
        "min", "max", "std", "var",
    }

    def is_numeric(column):

        return profiles.get(column, {}).get(
            "numeric_compatible", False
        )

    def validate_aggregation(
        column,
        aggregation,
        label,
    ):

        if column not in columns:

            errors.append(
                f"{label}: Column '{column}' does not exist."
            )

            return

        supported = profiles[column].get(
            "supported_aggregations", []
        )

        if aggregation not in supported:

            errors.append(
                f"{label}: Aggregation '{aggregation}' "
                f"is not supported for column '{column}'."
            )

    # =====================================
    # KPI VALIDATION
    # =====================================

    if not blueprint.kpi_cards:
        errors.append("At least one KPI is required.")

    seen_kpis = set()

    for kpi in blueprint.kpi_cards:

        label = f"KPI '{kpi.title}'"

        validate_aggregation(
            kpi.column,
            kpi.aggregation,
            label,
        )

        signature = (
            kpi.column,
            kpi.aggregation,
            kpi.calculation_type,
            kpi.secondary_column,
            kpi.secondary_aggregation,
        )

        if signature in seen_kpis:

            errors.append(
                f"{label}: Duplicate KPI calculation."
            )

        seen_kpis.add(signature)

        if kpi.calculation_type in {
            "ratio", "percentage"
        }:

            if not kpi.secondary_column:

                errors.append(
                    f"{label}: Secondary column is required."
                )

            elif not kpi.secondary_aggregation:

                errors.append(
                    f"{label}: Secondary aggregation is required."
                )

            else:

                validate_aggregation(
                    kpi.secondary_column,
                    kpi.secondary_aggregation,
                    label,
                )

        if kpi.calculation_type == "basic":

            if (
                kpi.secondary_column is not None
                or kpi.secondary_aggregation is not None
            ):

                errors.append(
                    f"{label}: Basic calculations must not "
                    "include secondary calculations."
                )

        if (
            kpi.format == "percentage"
            and kpi.calculation_type != "percentage"
        ):

            errors.append(
                f"{label}: Percentage formatting requires "
                "a percentage calculation."
            )

        if (
            kpi.calculation_type == "percentage"
            and kpi.format != "percentage"
        ):

            errors.append(
                f"{label}: Use percentage display format."
            )

    # =====================================
    # CHART VALIDATION
    # =====================================

    if not blueprint.charts:
        errors.append("At least one chart is required.")

    seen_charts = set()

    for chart in blueprint.charts:

        label = f"Chart '{chart.title}'"

        x = chart.x_axis
        y = chart.y_axis
        color = chart.color
        aggregation = chart.aggregation

        invalid_column = False

        for column in [x, y, color]:

            if column and column not in columns:

                errors.append(
                    f"{label}: Column '{column}' does not exist."
                )

                invalid_column = True

        if invalid_column:
            continue

        if not x:

            errors.append(
                f"{label}: An x-axis column is required."
            )

            continue

        # =====================================
        # ANALYTICAL QUALITY VALIDATION
        # =====================================

        for column in [x, y, color]:

            if not column:
                continue

            column_info = profiles[column]

            if column_info.get("is_constant", False):

                errors.append(
                    f"{label}: Column '{column}' is constant "
                    "and provides no meaningful variation."
                )

            if column_info.get("is_empty", False):

                errors.append(
                    f"{label}: Column '{column}' is empty."
                )

            if column_info.get("semantic_type") == "IDENTIFIER":

                errors.append(
                    f"{label}: Identifier column '{column}' "
                    "is unsuitable for this visualization."
                )

        # Composition requires multiple categories

        if chart.chart_type in {"pie", "treemap"}:

            if profiles[x].get("unique_count", 0) < 2:

                errors.append(
                    f"{label}: Composition charts require "
                    "at least two distinct categories."
                )

        # Scatter charts require different measures

        if chart.chart_type == "scatter" and x == y:

            errors.append(
                f"{label}: Scatter charts require "
                "two different numerical measures."
            )

        signature = (
            chart.chart_type,
            x,
            y,
            color,
            aggregation,
            chart.time_granularity,
            chart.top_n,
            chart.sort_by,
            chart.sort_order,
        )

        if signature in seen_charts:

            errors.append(
                f"{label}: Duplicate visualization."
            )

        seen_charts.add(signature)

        # Aggregation compatibility

        if aggregation:

            if y:

                validate_aggregation(
                    y,
                    aggregation,
                    label,
                )

                if y == x or y == color:

                    errors.append(
                        f"{label}: Measure and grouping "
                        "columns must differ."
                    )

            elif aggregation != "count":

                errors.append(
                    f"{label}: Aggregation requires "
                    "a measure column."
                )

        # Histogram validation

        if chart.chart_type == "histogram":

            if not is_numeric(x):

                errors.append(
                    f"{label}: Histogram requires "
                    "a numeric x-axis."
                )

            if y or aggregation:

                errors.append(
                    f"{label}: Histogram must have "
                    "null y_axis and aggregation."
                )

        # Scatter validation

        if chart.chart_type == "scatter":

            if not y or not is_numeric(x) or not is_numeric(y):

                errors.append(
                    f"{label}: Scatter requires "
                    "two numeric columns."
                )

        # Grouped chart validation

        if chart.chart_type in {
            "bar", "horizontal_bar",
            "line", "pie", "treemap",
        }:

            if not y and aggregation != "count":

                errors.append(
                    f"{label}: Requires a measure "
                    "or record-count aggregation."
                )

            if (
                y
                and not aggregation
                and not is_numeric(y)
            ):

                errors.append(
                    f"{label}: Measure must be numeric."
                )

        # Category cardinality

        unique_count = profiles[x].get(
            "unique_count", 0
        )

        if chart.chart_type in {
            "bar", "horizontal_bar",
        }:

            if unique_count > 20:

                if not chart.top_n or chart.top_n > 20:

                    errors.append(
                        f"{label}: High-cardinality chart "
                        "requires top_n of 20 or fewer."
                    )

                if not aggregation:

                    errors.append(
                        f"{label}: Ranked categories "
                        "require aggregation."
                    )

        # Ranking validation

        if chart.top_n is not None:

            if color and color != x:

                errors.append(
                    f"{label}: Top-N ranking cannot use "
                    "a separate color grouping."
                )

            if chart.chart_type not in {
                "bar", "horizontal_bar"
            }:

                errors.append(
                    f"{label}: Top-N is supported "
                    "only for bar charts."
                )

            if not aggregation:

                errors.append(
                    f"{label}: Ranking requires aggregation."
                )

            if chart.sort_by != "y":

                errors.append(
                    f"{label}: Ranking requires sort_by='y'."
                )

        # Composition charts

        if chart.chart_type in {
            "pie", "treemap"
        }:

            if aggregation not in {"sum", "count"}:

                errors.append(
                    f"{label}: Composition charts require "
                    "additive values or record counts."
                )

            if unique_count > 15:

                errors.append(
                    f"{label}: Too many categories "
                    "for a composition chart."
                )

            if y and aggregation == "sum":

                minimum = profiles[y].get(
                    "statistics", {}
                ).get("min")

                if minimum is not None and minimum < 0:

                    errors.append(
                        f"{label}: Composition measure "
                        "contains negative values."
                    )

        # Time granularity validation

        if chart.time_granularity:

            if x not in dataset_profile.get(
                "datetime_columns", []
            ):

                errors.append(
                    f"{label}: Time aggregation requires "
                    "a valid datetime column."
                )

            if not aggregation:

                errors.append(
                    f"{label}: Time grouping requires "
                    "an aggregation."
                )

    # =====================================
    # FILTER VALIDATION
    # =====================================

    for column in blueprint.filters:

        if column not in columns:

            errors.append(
                f"Filter '{column}' does not exist."
            )

            continue

        if profiles[column].get("unique_count", 0) < 2:

            errors.append(
                f"Filter '{column}' has insufficient "
                "distinct values."
            )

        if profiles[column].get("unique_count", 0) > 100:

            errors.append(
                f"Filter '{column}' has excessive cardinality."
            )

        if column in dataset_profile.get(
            "identifier_columns", []
        ):

            errors.append(
                f"Filter '{column}' is an identifier."
            )

    return errors

def recover_valid_blueprint(
    blueprint: DashboardBlueprint,
    dataset_profile: dict,
) -> DashboardBlueprint:

    """
    Retain valid AI-generated analytical instructions
    without inventing replacement KPIs or charts.
    """

    recovered = blueprint.model_copy(
        deep=True
    )

    recovered.kpi_cards = []
    recovered.charts = []
    recovered.filters = []

    # Retain valid KPIs

    for kpi in blueprint.kpi_cards:

        candidate = recovered.model_copy(
            deep=True
        )

        candidate.kpi_cards.append(kpi)

        errors = validate_blueprint(
            candidate,
            dataset_profile,
        )

        errors = [
            error for error in errors
            if error != "At least one chart is required."
        ]

        if not errors:

            recovered.kpi_cards.append(kpi)

        else:

            print(
                f"[Recovery] Rejected KPI: {kpi.title}"
            )

            for error in errors:
                print(f" - {error}")

    # Retain valid charts

    for chart in blueprint.charts:

        candidate = recovered.model_copy(
            deep=True
        )

        candidate.charts.append(chart)

        errors = validate_blueprint(
            candidate,
            dataset_profile,
        )

        errors = [
            error for error in errors
            if error != "At least one KPI is required."
        ]

        if not errors:

            recovered.charts.append(chart)

        else:

            print(
                f"[Recovery] Rejected chart: {chart.title}"
            )

            for error in errors:
                print(f" - {error}")

    # Retain valid filters

    profiles = dataset_profile.get(
        "column_profiles", {}
    )

    identifiers = dataset_profile.get(
        "identifier_columns", []
    )

    for column in dict.fromkeys(blueprint.filters):

        if column not in profiles:
            continue

        if column in identifiers:
            continue

        if not 2 <= profiles[column].get(
            "unique_count", 0
        ) <= 100:
            continue

        recovered.filters.append(column)

    # Remove planning claims that may no longer
    # describe the recovered dashboard accurately.

    recovered.business_questions = []
    recovered.objective = ""

    return recovered

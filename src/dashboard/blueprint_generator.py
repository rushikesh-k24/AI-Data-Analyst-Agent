"""
Blueprint Generator

Creates a complete dashboard blueprint
from the outputs of the AI engines.
"""

from __future__ import annotations

from typing import Any

from .dashboard_blueprint import (
    DashboardBlueprint,
    KPIBlueprint,
)

from .chart_engine import (
    build_chart_recommendations,
)


def generate_blueprint(
    metadata: dict[str, dict[str, Any]],
    relationships: list[dict[str, Any]],
) -> DashboardBlueprint:
    """
    Generate a dashboard blueprint
    automatically.
    """

    blueprint = DashboardBlueprint(
        charts=[],
    )

    blueprint.title = "AI Generated Dashboard"

    filter_count = 0

    for column, info in metadata.items():

        semantic = info.get(
            "semantic_type",
            "",
        )

        if (
            semantic in {
                "CATEGORY",
                "LOCATION",
                "BOOLEAN",
            }
            and filter_count < 8
        ):

            blueprint.filters.append(
                column
            )

            filter_count += 1

    kpi_count = 0

    for column, info in metadata.items():

        semantic = info.get(
            "semantic_type",
            "",
        )

        if (
            semantic in {
                "CURRENCY",
                "NUMERIC_MEASURE",
                "QUANTITY",
            }
            and kpi_count < 6
        ):

            blueprint.kpi_cards.append(

                KPIBlueprint(

                    title=column.replace(
                        "_",
                        " "
                    ).title(),

                    column=column,

                    aggregation=(
                        "mean"
                        if any(
                            keyword in column.lower()
                            for keyword in {
                                "age",
                                "salary",
                                "rating",
                                "score",
                                "price",
                            }
                        )
                        else "sum"
                    ),

                    format=(
                        "currency"
                        if semantic == "CURRENCY"
                        else "number"
                    ),

                    icon=(
                        "💰"
                        if semantic == "CURRENCY"
                        else "📦"
                        if semantic == "QUANTITY"
                        else "📊"
                    ),
                )
            )

            kpi_count += 1

    blueprint.charts = build_chart_recommendations(
        relationships,
    )

    return blueprint

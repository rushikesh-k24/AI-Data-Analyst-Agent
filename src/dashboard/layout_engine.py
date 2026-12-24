"""
Dashboard Layout Engine

Determines where every chart should be placed
inside the dashboard.
"""

from __future__ import annotations

from dataclasses import dataclass

from .chart_models import ChartRecommendation, ChartType


@dataclass
class LayoutSection:
    """
    Represents one dashboard row.
    """

    columns: int

    charts: list[ChartRecommendation]


def build_layout(
    recommendations: list[ChartRecommendation],
) -> list[LayoutSection]:
    """
    Build an intelligent dashboard layout.
    """

    layout: list[LayoutSection] = []

    large_chart_types = {
        ChartType.LINE,
        ChartType.SCATTER,
        ChartType.MAP,
        ChartType.HEATMAP,
    }

    medium_chart_types = {
        ChartType.BAR,
        ChartType.HORIZONTAL_BAR,
        ChartType.BOX,
        ChartType.HISTOGRAM,
    }

    small_chart_types = {
        ChartType.PIE,
        ChartType.DONUT,
    }

    remaining = recommendations.copy()

    # --------------------------
    # Large charts (full width)
    # --------------------------

    for chart in remaining[:]:

        if chart.chart_type in large_chart_types:

            layout.append(
                LayoutSection(
                    columns=1,
                    charts=[chart],
                )
            )

            remaining.remove(chart)

    # --------------------------
    # Medium charts (2 per row)
    # --------------------------

    medium = [
        chart
        for chart in remaining
        if chart.chart_type in medium_chart_types
    ]

    for i in range(0, len(medium), 2):

        layout.append(
            LayoutSection(
                columns=2,
                charts=medium[i:i + 2],
            )
        )

    remaining = [
        chart
        for chart in remaining
        if chart not in medium
    ]

    # --------------------------
    # Small charts (3 per row)
    # --------------------------

    small = [
        chart
        for chart in remaining
        if chart.chart_type in small_chart_types
    ]

    for i in range(0, len(small), 3):

        layout.append(
            LayoutSection(
                columns=3,
                charts=small[i:i + 3],
            )
        )

    return layout


"""
Dashboard Blueprint

This module converts the Dashboard AI output
into a dashboard configuration that can be rendered by
streamlit

It contains NO Streamlit code.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .dashboard_ai_engine import DashboardAIResult


class KPIBlueprint(BaseModel):

    title: str = Field(
        min_length=1,
        description="Meaningful business KPI selected by AI",
    )

    description: str = Field(
        default="",
        description="Business significance of the KPI",
    )

    column: str = Field(
        min_length=1,
        description="Existing dataset column",
    )

    aggregation: Literal[
        "sum",
        "mean",
        "count",
        "nunique",
        "median",
        "min",
        "max",
        "std",
        "var",
    ]

    calculation_type: Literal[
        "basic",
        "ratio",
        "percentage",
    ] = "basic"

    secondary_column: str | None = None

    secondary_aggregation: Literal[
        "sum",
        "mean",
        "count",
        "nunique",
        "median",
        "min",
        "max",
        "std",
        "var",
    ] | None = None

    format: Literal[
        "number",
        "currency",
        "percentage",
    ] = "number"

    icon: str = "📊"


class ChartBlueprint(BaseModel):

    title: str = Field(
        min_length=1,
        description="Meaningful analytical chart title",
    )

    description: str = Field(
        default="",
        description="Business question answered by the chart",
    )

    chart_type: Literal[
        "bar",
        "horizontal_bar",
        "line",
        "scatter",
        "pie",
        "histogram",
        "treemap",
    ]

    x_axis: str | None = None

    y_axis: str | None = None

    color: str | None = None

    aggregation: Literal[
        "sum",
        "mean",
        "count",
        "nunique",
        "median",
        "min",
        "max",
        "std",
        "var",
    ] | None = None

    sort_by: Literal[
        "x",
        "y",
    ] | None = None

    sort_order: Literal[
        "ascending",
        "descending",
    ] = "descending"

    top_n: int | None = Field(
        default=None,
        ge=1,
        le=50,
        description="Optional limit for ranked categories",
    )

    time_granularity: Literal[
        "day",
        "week",
        "month",
        "quarter",
        "year",
    ] | None = None

class DashboardBlueprint(BaseModel):

    title: str = Field(
        min_length=1,
        description="Dataset-specific dashboard title",
    )

    domain: str = Field(
        min_length=1,
        description="Business domain identified by AI",
    )

    kpi_cards: list[KPIBlueprint] = Field(
        min_length=1,
        description="Relevant business KPIs independently selected by AI",
    )

    objective: str = Field(
        default="",
        description="Primary analytical objective of the dashboard",
    )

    business_questions: list[str] = Field(
        default_factory=list,
        description="Important business questions addressed by the dashboard",
    )

    charts: list[ChartBlueprint] = Field(
        min_length=1,
        description="Meaningful visualizations independently selected by AI",
    )

    filters: list[str] = Field(
        default_factory=list,
        description="Relevant dataset columns selected for filtering",
    )

    drill_hierarchy: list[str] = Field(
        default_factory=list
    )

    insights_enabled: bool = True

    pdf_enabled: bool = True

    llm_enabled: bool = True



def build_dashboard_blueprint(
    dashboard_ai: DashboardAIResult,
) -> DashboardBlueprint:
    """
    Convert Dashboard AI output into a
    validated dashboard blueprint.
    """

    blueprint = DashboardBlueprint(
        title=f"{dashboard_ai.domain.title()} Dashboard",

        domain=dashboard_ai.domain,

        kpi_cards=dashboard_ai.kpi_cards,

        charts=[
            ChartBlueprint(
                title=chart.get("title", "Chart"),
                chart_type=chart.get(
                    "chart_type",
                    chart.get("type", "bar"),
                ),
                x_axis=chart.get("x"),
                y_axis=chart.get("y"),
                color=chart.get("color"),
                aggregation=chart.get("aggregation"),
            )
            for chart in dashboard_ai.recommended_charts
        ],

        filters=dashboard_ai.recommended_filters,

        drill_hierarchy=dashboard_ai.drill_hierarchy,

        llm_enabled=dashboard_ai.llm_required,
    )

    return blueprint

"""
Dynamic Chart Engine

Provides:
- Chart recommendations
- Analytical chart data preparation
- Dynamic aggregation
- Time-series grouping
- Ranking and sorting
- Plotly visualization generation
- Reusable chart data for AI evidence extraction

Contains no Streamlit code.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px

from .dashboard_blueprint import ChartBlueprint


# ==========================================
# CONFIGURATION
# ==========================================

CHART_MAPPING = {
    "trend": "line",
    "comparison": "bar",
    "correlation": "scatter",
    "distribution": "histogram",
    "ranking": "horizontal_bar",
    "composition": "pie",
    "hierarchy": "treemap",
}

MAX_CHARTS = 8

SUPPORTED_CHART_TYPES = {
    "bar",
    "horizontal_bar",
    "line",
    "scatter",
    "pie",
    "histogram",
    "treemap",
}

SUPPORTED_AGGREGATIONS = {
    "sum",
    "mean",
    "count",
    "nunique",
    "median",
    "min",
    "max",
    "std",
    "var",
}

TIME_FREQUENCIES = {
    "day": "D",
    "week": "W",
    "month": "M",
    "quarter": "Q",
    "year": "Y",
}


# ==========================================
# LEGACY CHART RECOMMENDATION FUNCTIONS
# ==========================================

def _get_chart_type(
    relationship: dict[str, Any],
) -> str:

    return CHART_MAPPING.get(
        relationship.get("relationship", ""),
        relationship.get("recommended_chart", "bar"),
    )


def _build_chart_title(
    relationship: dict[str, Any],
) -> str:

    return relationship.get(
        "title",
        "Untitled Chart",
    )


def _build_chart_blueprint(
    relationship: dict[str, Any],
) -> ChartBlueprint:

    return ChartBlueprint(
        title=_build_chart_title(relationship),
        chart_type=_get_chart_type(relationship),
        x_axis=relationship.get("x"),
        y_axis=relationship.get("y"),
        aggregation=relationship.get("aggregation"),
    )


def build_chart_recommendations(
    relationships: list[dict[str, Any]],
) -> list[ChartBlueprint]:

    """
    Preserve compatibility with the existing
    relationship recommendation engine.
    """

    chart_blueprints = []

    seen = set()

    sorted_relationships = sorted(
        relationships,
        key=lambda relationship: relationship.get(
            "confidence", 0.0
        ),
        reverse=True,
    )

    for relationship in sorted_relationships:

        chart_type = _get_chart_type(relationship)

        if chart_type not in SUPPORTED_CHART_TYPES:
            continue

        chart = _build_chart_blueprint(
            relationship
        )

        if not chart.x_axis:
            continue

        if (
            chart.chart_type != "histogram"
            and chart.y_axis is None
            and chart.aggregation != "count"
        ):
            continue

        chart_key = (
            chart.chart_type,
            chart.x_axis,
            chart.y_axis,
            chart.aggregation,
        )

        if chart_key in seen:
            continue

        seen.add(chart_key)

        chart_blueprints.append(chart)

        if len(chart_blueprints) >= MAX_CHARTS:
            break

    return chart_blueprints


# ==========================================
# ANALYTICAL CHART DATA PREPARATION
# ==========================================

def prepare_chart_data(
    dataframe: pd.DataFrame,
    chart: ChartBlueprint,
):
    """
    Prepare analytical data according to
    AI-generated visualization instructions.

    The prepared data is shared by:
    - Dashboard visualization
    - Analytical Evidence Builder
    - AI Insights Agent
    - Business Report Generator

    No business-specific chart selection
    is performed here.
    """

    chart_type = chart.chart_type

    x = chart.x_axis
    y = chart.y_axis
    color = chart.color
    aggregation = chart.aggregation

    # =====================================
    # BASIC VALIDATION
    # =====================================

    if dataframe.empty:
        raise ValueError(
            "The dataset is empty."
        )

    if chart_type not in SUPPORTED_CHART_TYPES:
        raise ValueError(
            f"Unsupported chart type: {chart_type}"
        )

    if not x:
        raise ValueError(
            "An x-axis is required."
        )

    for column in [x, y, color]:

        if column and column not in dataframe.columns:

            raise ValueError(
                f"Column '{column}' does not exist."
            )

    if aggregation and aggregation not in SUPPORTED_AGGREGATIONS:

        raise ValueError(
            f"Unsupported aggregation: {aggregation}"
        )

    if chart_type == "histogram":

        if y or aggregation:

            raise ValueError(
                "Histogram requires only a numeric x-axis."
            )

    elif chart_type == "scatter":

        if not y:

            raise ValueError(
                "Scatter requires two numerical columns."
            )

    elif not y and aggregation != "count":

        raise ValueError(
            "Chart requires a measure or record count."
        )

    # Work on a copy to preserve the original dataset.

    plot_data = dataframe.copy()

    # =====================================
    # TIME GROUPING
    # =====================================

    if chart.time_granularity:

        if not aggregation:

            raise ValueError(
                "Time grouping requires aggregation."
            )

        frequency = TIME_FREQUENCIES.get(
            chart.time_granularity
        )

        if frequency is None:

            raise ValueError(
                "Unsupported time granularity: "
                f"{chart.time_granularity}"
            )

        dates = pd.to_datetime(
            plot_data[x],
            errors="coerce",
            format="mixed",
            utc=True,
        )

        invalid_dates = (
            plot_data[x].notna()
            & dates.isna()
        )

        if invalid_dates.any():

            raise ValueError(
                f"Column '{x}' contains invalid dates."
            )

        # Normalize timestamps before period grouping.

        dates = dates.dt.tz_convert(None)

        plot_data[x] = (
            dates.dt.to_period(frequency)
            .dt.start_time
        )

    # =====================================
    # NUMERIC CONVERSION
    # =====================================

    numeric_columns = []

    if chart_type in {
        "scatter",
        "histogram",
    }:

        numeric_columns.append(x)

    if y and aggregation not in {
        "count",
        "nunique",
    }:

        numeric_columns.append(y)

    for column in set(numeric_columns):

        converted = pd.to_numeric(
            plot_data[column],
            errors="coerce",
        )

        invalid_values = (
            plot_data[column].notna()
            & converted.isna()
        )

        if invalid_values.any():

            raise ValueError(
                f"Column '{column}' contains "
                "non-numeric values."
            )

        if not np.isfinite(
            converted.dropna()
        ).all():

            raise ValueError(
                f"Column '{column}' contains "
                "infinite numerical values."
            )

        plot_data[column] = converted

    # =====================================
    # GROUPED AGGREGATION
    # =====================================

    if aggregation:

        group_columns = [x]

        if color and color != x:

            group_columns.append(color)

        if y in group_columns:

            raise ValueError(
                "Grouping and measure columns "
                "must differ."
            )

        if chart_type == "histogram":

            raise ValueError(
                "Histogram cannot use pre-aggregation."
            )

        # Count records without inventing a source column.

        if aggregation == "count" and not y:

            y = "__record_count__"

            while y in plot_data.columns:

                y += "_"

            plot_data = (
                plot_data
                .groupby(
                    group_columns,
                    observed=True,
                )
                .size()
                .reset_index(name=y)
            )

        elif y:

            grouped = plot_data.groupby(
                group_columns,
                observed=True,
            )[y]

            if aggregation == "sum":

                plot_data = (
                    grouped
                    .sum(min_count=1)
                    .reset_index()
                )

            else:

                plot_data = (
                    grouped
                    .agg(aggregation)
                    .reset_index()
                )

        else:

            raise ValueError(
                "Aggregation requires a measure."
            )

    # =====================================
    # REMOVE UNPLOTTABLE RECORDS
    # =====================================

    required_columns = [x]

    if y:

        required_columns.append(y)

    if color:

        required_columns.append(color)

    required_columns = list(
        dict.fromkeys(required_columns)
    )

    plot_data = plot_data.dropna(
        subset=required_columns
    )

    # =====================================
    # SORTING AND TOP-N RANKING
    # =====================================

    if chart.top_n is not None:

        if chart_type not in {
            "bar",
            "horizontal_bar",
        }:

            raise ValueError(
                "Top-N ranking is supported "
                "only for bar charts."
            )

        if chart.top_n <= 0:

            raise ValueError(
                "Top-N must be greater than zero."
            )

        if color and color != x:

            raise ValueError(
                "Top-N ranking with a separate "
                "color group is not supported."
            )

        if not aggregation:

            raise ValueError(
                "Ranking requires aggregation."
            )

        if chart.sort_by != "y":

            raise ValueError(
                "Ranking requires sorting by the measure."
            )

    sort_column = None

    if chart.sort_by == "x":

        sort_column = x

    elif chart.sort_by == "y":

        sort_column = y

    if sort_column:

        plot_data = plot_data.sort_values(
            by=sort_column,
            ascending=(
                chart.sort_order == "ascending"
            ),
            na_position="last",
        )

    if chart.top_n is not None:

        plot_data = plot_data.head(
            chart.top_n
        )

    # =====================================
    # TEMPORAL ORDERING
    # =====================================

    if chart_type == "line":

        plot_data = plot_data.sort_values(
            by=x
        )

    # =====================================
    # FINAL DATA VALIDATION
    # =====================================

    if plot_data.empty:

        raise ValueError(
            "No data available for this chart."
        )

    if y:

        numeric_values = pd.to_numeric(
            plot_data[y],
            errors="coerce",
        )

        if numeric_values.isna().any():

            raise ValueError(
                "Chart measure contains invalid values."
            )

        if not np.isfinite(numeric_values).all():

            raise ValueError(
                "Chart measure contains infinite values."
            )

        plot_data[y] = numeric_values

    # Validate composition before returning evidence.

    if chart_type in {
        "pie",
        "treemap",
    }:

        if not y:

            raise ValueError(
                "Composition chart requires a measure."
            )

        if (plot_data[y] < 0).any():

            raise ValueError(
                "Composition values cannot be negative."
            )

        if plot_data[y].sum() <= 0:

            raise ValueError(
                "Composition requires a positive total."
            )

    # Reset index for consistent evidence extraction.

    plot_data = plot_data.reset_index(
        drop=True
    )

    return plot_data, x, y, color


# ==========================================
# DYNAMIC VISUALIZATION GENERATION
# ==========================================

def generate_dynamic_chart(
    dataframe: pd.DataFrame,
    chart: ChartBlueprint,
):
    """
    Generate Plotly visualizations using
    the analytical data prepared from
    AI-selected chart instructions.
    """

    chart_type = chart.chart_type

    plot_data, x, y, color = prepare_chart_data(
        dataframe=dataframe,
        chart=chart,
    )

    # =====================================
    # BAR CHART
    # =====================================

    if chart_type == "bar":

        fig = px.bar(
            plot_data,
            x=x,
            y=y,
            color=color,
            title=chart.title,
        )

    # =====================================
    # HORIZONTAL BAR CHART
    # =====================================

    elif chart_type == "horizontal_bar":

        fig = px.bar(
            plot_data,
            x=y,
            y=x,
            color=color,
            orientation="h",
            title=chart.title,
        )

        fig.update_yaxes(
            autorange="reversed"
        )

    # =====================================
    # LINE CHART
    # =====================================

    elif chart_type == "line":

        fig = px.line(
            plot_data,
            x=x,
            y=y,
            color=color,
            title=chart.title,
            markers=True,
        )

    # =====================================
    # SCATTER CHART
    # =====================================

    elif chart_type == "scatter":

        fig = px.scatter(
            plot_data,
            x=x,
            y=y,
            color=color,
            title=chart.title,
            opacity=0.6,
        )

    # =====================================
    # HISTOGRAM
    # =====================================

    elif chart_type == "histogram":

        fig = px.histogram(
            plot_data,
            x=x,
            color=color,
            title=chart.title,
        )

    # =====================================
    # PIE CHART
    # =====================================

    elif chart_type == "pie":

        fig = px.pie(
            plot_data,
            names=x,
            values=y,
            title=chart.title,
            hole=0.35,
        )

    # =====================================
    # TREEMAP
    # =====================================

    elif chart_type == "treemap":

        fig = px.treemap(
            plot_data,
            path=[x],
            values=y,
            title=chart.title,
        )

    else:

        raise ValueError(
            f"Unsupported chart type: {chart_type}"
        )

    # =====================================
    # VISUAL STYLING
    # =====================================

    fig.update_layout(
        template="plotly_white",
        autosize=True,
        height=420,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=30,
        ),
        font=dict(
            size=12,
        ),
        hoverlabel=dict(
            font_size=13,
        ),
    )

    return fig

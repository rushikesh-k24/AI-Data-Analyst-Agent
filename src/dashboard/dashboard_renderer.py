"""
Dynamic AI Dashboard Renderer.

Renders AI-selected KPIs, charts and filters
using Streamlit.

Returns the filtered dataset for AI reporting.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from .dashboard_blueprint import (
    DashboardBlueprint,
    ChartBlueprint,
)

from .kpi_engine import calculate_advanced_kpi
from .chart_engine import generate_dynamic_chart


# ==========================================
# KPI FORMATTING
# ==========================================

def format_kpi_value(value, format_type: str):

    if value is None:
        return "N/A"

    format_type = format_type.lower()

    if format_type == "currency":
        return f"{value:,.2f}"

    if format_type == "percentage":
        return f"{value:,.2f}%"

    if isinstance(value, int):
        return f"{value:,}"

    return f"{value:,.2f}"


# ==========================================
# DYNAMIC KPI RENDERING
# ==========================================

def render_kpi_cards(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
) -> None:

    if not blueprint.kpi_cards:

        st.info("No KPIs selected by AI.")

        return

    kpis = blueprint.kpi_cards

    for start in range(0, len(kpis), 4):

        row_kpis = kpis[start:start + 4]

        columns = st.columns(len(row_kpis))

        for column_ui, kpi in zip(
            columns,
            row_kpis,
        ):

            with column_ui:

                try:

                    value = calculate_advanced_kpi(
                        dataframe=dataframe,
                        kpi=kpi,
                    )

                    formatted_value = format_kpi_value(
                        value,
                        kpi.format,
                    )

                    st.metric(
                        label=f"{kpi.icon} {kpi.title}",
                        value=formatted_value,
                    )

                    if kpi.description:

                        st.caption(kpi.description)

                except Exception as error:

                    st.metric(
                        label=kpi.title,
                        value="N/A",
                    )

                    st.caption(str(error))


# ==========================================
# DYNAMIC CHART RENDERING
# ==========================================

def render_chart(
    dataframe: pd.DataFrame,
    recommendation: ChartBlueprint,
    key: str | None = None,
) -> None:

    try:

        figure = generate_dynamic_chart(
            dataframe=dataframe,
            chart=recommendation,
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
            key=key,
        )

        if recommendation.description:

            st.caption(
                recommendation.description
            )

    except Exception as error:

        st.warning(
            f"Unable to generate: "
            f"{recommendation.title}"
        )

        st.caption(str(error))


# ==========================================
# DYNAMIC DASHBOARD FILTERS
# ==========================================

def render_filters(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
) -> pd.DataFrame:

    filtered_df = dataframe.copy()

    if not blueprint.filters:

        return filtered_df

    st.sidebar.subheader("Dashboard Filters")

    for index, column in enumerate(
        dict.fromkeys(blueprint.filters)
    ):

        if column not in dataframe.columns:

            continue

        unique_values = (
            dataframe[column]
            .dropna()
            .unique()
            .tolist()
        )

        if len(unique_values) <= 1:

            continue

        options = sorted(
            unique_values,
            key=str,
        )

        selected_values = st.sidebar.multiselect(

            label=column,

            options=options,

            default=options,

            key=f"dashboard_filter_{index}_{column}",

        )

        if len(selected_values) != len(options):

            filtered_df = filtered_df[

                filtered_df[column].isin(
                    selected_values
                )

            ]

    return filtered_df


# ==========================================
# COMPLETE DASHBOARD RENDERING
# ==========================================

def render_dashboard(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
) -> pd.DataFrame:

    """
    Render the AI-generated dashboard and
    return its currently filtered dataset.
    """

    st.title(blueprint.title)

    st.caption(
        f"Business Domain: {blueprint.domain}"
    )

    filtered_df = render_filters(
        dataframe,
        blueprint,
    )

    st.caption(

        f"Showing {len(filtered_df):,} "

        f"of {len(dataframe):,} records | "

        f"{len(dataframe.columns)} columns"

    )

    if filtered_df.empty:

        st.warning(
            "No records match the selected filters."
        )

        return filtered_df

    st.divider()

    # =====================================
    # KPI SECTION
    # =====================================

    st.subheader("Key Performance Indicators")

    render_kpi_cards(
        filtered_df,
        blueprint,
    )

    st.divider()

    # =====================================
    # VISUALIZATION SECTION
    # =====================================

    st.subheader("Dashboard Visualizations")

    charts = blueprint.charts

    if not charts:

        st.info("No charts selected by AI.")

        return filtered_df

    for start in range(0, len(charts), 2):

        row_charts = charts[start:start + 2]

        columns = st.columns(len(row_charts))

        for offset, (column_ui, chart) in enumerate(
            zip(columns, row_charts)
        ):

            with column_ui:

                render_chart(

                    dataframe=filtered_df,

                    recommendation=chart,

                    key=f"ai_chart_{start + offset}",

                )

    return filtered_df

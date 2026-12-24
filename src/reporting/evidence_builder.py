"""
Analytical Evidence Builder.

Extracts calculated analytical evidence for
AI-generated business insights and reports.

Features:
- KPI evidence
- Statistical evidence
- Anomaly detection
- Relationship analysis
- Temporal trend analysis
- Category comparison
- Distribution analysis
- Composition analysis
- Chart-level evidence

No business-specific insights are hardcoded.
"""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)

from src.dashboard.kpi_engine import (
    calculate_advanced_kpi,
)

from src.dashboard.chart_engine import (
    prepare_chart_data,
)

from src.reporting.opportunity_engine import (
    build_business_opportunity_evidence,
)

from src.reporting.financial_impact_engine import (
    build_financial_impact_evidence,
)


# ==========================================
# JSON COMPATIBILITY
# ==========================================

def safe_value(value):

    """
    Convert values into JSON-compatible data.
    """

    if value is None or pd.isna(value):
        return None

    try:

        number = float(value)

        if not math.isfinite(number):
            return None

        return round(number, 4)

    except (TypeError, ValueError):

        return str(value)


# ==========================================
# NUMERICAL DATA PREPARATION
# ==========================================

def get_numeric_values(
    dataframe: pd.DataFrame,
    column: str,
) -> pd.Series:

    numeric = pd.to_numeric(
        dataframe[column],
        errors="coerce",
    ).dropna()

    numeric = numeric[
        numeric.map(math.isfinite)
    ]

    return numeric


# ==========================================
# KPI EVIDENCE
# ==========================================

def build_kpi_evidence(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
) -> list[dict[str, Any]]:

    evidence = []

    for index, kpi in enumerate(
        blueprint.kpi_cards,
        start=1,
    ):

        try:

            value = calculate_advanced_kpi(
                dataframe=dataframe,
                kpi=kpi,
            )

            evidence.append({

                "evidence_id": f"KPI_{index}",

                "title": kpi.title,

                "column": kpi.column,

                "aggregation": kpi.aggregation,

                "calculation_type": (
                    kpi.calculation_type
                ),

                "secondary_column": (
                    kpi.secondary_column
                ),

                "secondary_aggregation": (
                    kpi.secondary_aggregation
                ),

                "format": kpi.format,

                "value": safe_value(value),

                "description": kpi.description,

            })

        except Exception as error:

            evidence.append({

                "evidence_id": f"KPI_{index}",

                "title": kpi.title,

                "value": None,

                "error": str(error),

            })

    return evidence


# ==========================================
# STATISTICAL EVIDENCE
# ==========================================

def build_statistical_evidence(
    dataframe: pd.DataFrame,
    dataset_profile: dict,
) -> list[dict[str, Any]]:

    evidence = []

    measures = dataset_profile.get(
        "candidate_measures", []
    )

    for index, column in enumerate(
        measures,
        start=1,
    ):

        if column not in dataframe.columns:
            continue

        numeric = get_numeric_values(
            dataframe,
            column,
        )

        if numeric.empty:
            continue

        evidence.append({

            "evidence_id": f"STAT_{index}",

            "column": column,

            "count": int(numeric.count()),

            "minimum": safe_value(numeric.min()),

            "maximum": safe_value(numeric.max()),

            "mean": safe_value(numeric.mean()),

            "median": safe_value(numeric.median()),

            "standard_deviation": safe_value(
                numeric.std()
            ),

            "first_quartile": safe_value(
                numeric.quantile(0.25)
            ),

            "third_quartile": safe_value(
                numeric.quantile(0.75)
            ),

        })

    return evidence


# ==========================================
# ANOMALY EVIDENCE
# ==========================================

def build_anomaly_evidence(
    dataframe: pd.DataFrame,
    dataset_profile: dict,
) -> list[dict[str, Any]]:

    evidence = []

    measures = dataset_profile.get(
        "candidate_measures", []
    )

    for index, column in enumerate(
        measures,
        start=1,
    ):

        if column not in dataframe.columns:
            continue

        numeric = get_numeric_values(
            dataframe,
            column,
        )

        if len(numeric) < 4:
            continue

        q1 = numeric.quantile(0.25)

        q3 = numeric.quantile(0.75)

        iqr = q3 - q1

        if iqr <= 0:
            continue

        lower_bound = q1 - 1.5 * iqr

        upper_bound = q3 + 1.5 * iqr

        outliers = numeric[
            (numeric < lower_bound)
            | (numeric > upper_bound)
        ]

        evidence.append({

            "evidence_id": f"ANOMALY_{index}",

            "column": column,

            "method": "IQR",

            "observations": len(numeric),

            "lower_bound": safe_value(
                lower_bound
            ),

            "upper_bound": safe_value(
                upper_bound
            ),

            "outlier_count": int(len(outliers)),

            "outlier_percentage": safe_value(
                len(outliers) / len(numeric) * 100
            ),

        })

    return evidence


# ==========================================
# RELATIONSHIP EVIDENCE
# ==========================================

def build_relationship_evidence(
    dataframe: pd.DataFrame,
    dataset_profile: dict,
) -> list[dict[str, Any]]:

    measures = list(dict.fromkeys([

        column

        for column in dataset_profile.get(
            "candidate_measures", []
        )

        if column in dataframe.columns

    ]))

    if len(measures) < 2:
        return []

    numeric = dataframe[measures].apply(
        pd.to_numeric,
        errors="coerce",
    )

    numeric = numeric.replace(
        [float("inf"), float("-inf")],
        float("nan"),
    )

    correlations = numeric.corr(
        min_periods=3
    )

    evidence = []

    for index, first in enumerate(measures):

        for second in measures[index + 1:]:

            value = safe_value(
                correlations.loc[first, second]
            )

            if value is None:
                continue

            evidence.append({

                "column_1": first,

                "column_2": second,

                "correlation": value,

                "paired_observations": int(
                    numeric[[first, second]]
                    .dropna()
                    .shape[0]
                ),

                "method": "Pearson",

            })

    evidence.sort(

        key=lambda item: abs(
            item["correlation"]
        ),

        reverse=True,

    )

    # Limit evidence size for the local LLM.

    evidence = evidence[:10]

    for index, item in enumerate(
        evidence,
        start=1,
    ):

        item["evidence_id"] = f"REL_{index}"

    return evidence


# ==========================================
# CHART-LEVEL ANALYTICAL EVIDENCE
# ==========================================

def build_chart_evidence(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
    dataset_profile: dict,
) -> list[dict[str, Any]]:

    """
    Extract calculated evidence from
    AI-selected dashboard visualizations.
    """

    evidence = []

    opportunities = dataset_profile.get(
        "analytical_opportunities", {}
    )

    temporal_columns = set(

        dataset_profile.get(
            "datetime_columns", []
        )

        + opportunities.get(
            "available_temporal_columns", []
        )

    )

    for index, chart in enumerate(
        getattr(blueprint, "charts", []),
        start=1,
    ):

        item = {

            "evidence_id": f"CHART_{index}",

            "title": chart.title,

            "chart_type": chart.chart_type,

            "x_axis": chart.x_axis,

            "y_axis": chart.y_axis,

            "aggregation": chart.aggregation,

            "time_granularity": (
                chart.time_granularity
            ),

            "top_n": chart.top_n,

        }

        try:

            data, x, y, color = prepare_chart_data(
                dataframe=dataframe,
                chart=chart,
            )

            item["plotted_records"] = len(data)

            item["color_group"] = color

            item["distinct_x_values"] = int(
                data[x].nunique()
            )

            item["prepared_measure"] = y

            item["evidence_scope"] = (

                "Ranked chart subset"

                if chart.top_n is not None

                else "Prepared chart data"

            )

            # =====================================
            # DISTRIBUTION ANALYSIS
            # =====================================

            if chart.chart_type == "histogram":

                values = data[x]

                item["distribution"] = {

                    "count": int(values.count()),

                    "minimum": safe_value(
                        values.min()
                    ),

                    "maximum": safe_value(
                        values.max()
                    ),

                    "mean": safe_value(
                        values.mean()
                    ),

                    "median": safe_value(
                        values.median()
                    ),

                    "standard_deviation": safe_value(
                        values.std()
                    ),

                    "first_quartile": safe_value(
                        values.quantile(0.25)
                    ),

                    "third_quartile": safe_value(
                        values.quantile(0.75)
                    ),

                }

            # =====================================
            # RELATIONSHIP ANALYSIS
            # =====================================

            elif chart.chart_type == "scatter":

                item["relationship"] = {

                    "correlation": safe_value(
                        data[x].corr(
                            data[y],
                            min_periods=3,
                        )
                    ),

                    "paired_observations": len(data),

                    "method": "Pearson",

                }

            # =====================================
            # TEMPORAL AND COMPARATIVE ANALYSIS
            # =====================================

            elif y:

                groups = (

                    data.groupby(
                        color,
                        observed=True,
                    )

                    if color and color != x

                    else [(None, data)]

                )

                group_evidence = []

                for group_name, group in groups:

                    if group.empty:
                        continue

                    highest = group.loc[
                        group[y].idxmax()
                    ]

                    lowest = group.loc[
                        group[y].idxmin()
                    ]

                    summary = {

                        "group": (

                            str(group_name)

                            if group_name is not None

                            else None

                        ),

                        "observations": len(group),

                        "highest": {

                            "label": str(highest[x]),

                            "value": safe_value(
                                highest[y]
                            ),

                        },

                        "lowest": {

                            "label": str(lowest[x]),

                            "value": safe_value(
                                lowest[y]
                            ),

                        },

                        "mean_plotted_value": safe_value(
                            group[y].mean()
                        ),

                    }

                    # =============================
                    # TIME-SERIES ANALYSIS
                    # =============================

                    is_temporal = (

                        x in temporal_columns

                        or chart.time_granularity
                        is not None

                        or pd.api.types.is_datetime64_any_dtype(
                            group[x]
                        )

                    )

                    if (
                        chart.chart_type == "line"
                        and is_temporal
                    ):

                        ordered = group.copy()

                        date_column = "_evidence_date"

                        while date_column in ordered.columns:

                            date_column += "_"

                        ordered[date_column] = (
                            pd.to_datetime(
                                ordered[x],
                                errors="coerce",
                                format="mixed",
                                utc=True,
                            )
                        )

                        ordered = ordered.dropna(
                            subset=[date_column]
                        ).sort_values(
                            date_column
                        )

                        if (

                            len(ordered) >= 2

                            and ordered[
                                date_column
                            ].is_unique

                        ):

                            first = ordered.iloc[0]

                            last = ordered.iloc[-1]

                            start_value = float(
                                first[y]
                            )

                            end_value = float(
                                last[y]
                            )

                            change = (
                                end_value - start_value
                            )

                            percentage_change = (

                                change / start_value * 100

                                if start_value > 0

                                else None

                            )

                            summary["trend"] = {

                                "start_period": str(
                                    first[x]
                                ),

                                "end_period": str(
                                    last[x]
                                ),

                                "start_value": safe_value(
                                    start_value
                                ),

                                "end_value": safe_value(
                                    end_value
                                ),

                                "absolute_change": safe_value(
                                    change
                                ),

                                "percentage_change": safe_value(
                                    percentage_change
                                ),

                                "direction": (

                                    "increased"

                                    if change > 0

                                    else "decreased"

                                    if change < 0

                                    else "unchanged"

                                ),

                            }

                        else:

                            summary["trend_limitation"] = (

                                "Insufficient unique temporal "
                                "observations for endpoint "
                                "comparison."

                            )

                    # =============================
                    # CATEGORY COMPARISON
                    # =============================

                    if chart.chart_type in {

                        "bar",

                        "horizontal_bar",

                    }:

                        ranked = group.sort_values(
                            y,
                            ascending=False,
                        ).head(5)

                        summary[
                            "highest_plotted_values"
                        ] = [

                            {

                                "category": str(row[x]),

                                "value": safe_value(
                                    row[y]
                                ),

                            }

                            for _, row in ranked.iterrows()

                        ]

                    group_evidence.append(
                        summary
                    )

                # Keep the LLM input manageable.

                group_evidence.sort(

                    key=lambda group: group[
                        "observations"
                    ],

                    reverse=True,

                )

                item["total_groups"] = len(
                    group_evidence
                )

                item["group_summaries"] = (
                    group_evidence[:10]
                )

                item["group_summaries_truncated"] = (
                    len(group_evidence) > 10
                )

                # =====================================
                # COMPOSITION ANALYSIS
                # =====================================

                if chart.chart_type in {

                    "pie",

                    "treemap",

                }:

                    composition = (

                        data.groupby(
                            x,
                            observed=True,
                        )[y]

                        .sum()

                        .sort_values(
                            ascending=False
                        )

                    )

                    total = composition.sum()

                    if total > 0:

                        item["composition"] = {

                            "total": safe_value(
                                total
                            ),

                            "category_count": len(
                                composition
                            ),

                            "largest_contributors": [

                                {

                                    "category": str(label),

                                    "value": safe_value(
                                        value
                                    ),

                                    "percentage": safe_value(
                                        value / total * 100
                                    ),

                                }

                                for label, value in
                                composition.head(5).items()

                            ],

                        }

        except Exception as error:

            item["error"] = str(error)

        evidence.append(item)

    return evidence


# ==========================================
# COMPLETE ANALYTICAL EVIDENCE
# ==========================================

# ==========================================
# COMPLETE ANALYTICAL EVIDENCE
# ==========================================

def build_analytical_evidence(
    dataframe: pd.DataFrame,
    blueprint: DashboardBlueprint,
    dataset_profile: dict,
) -> dict[str, Any]:

    """
    Build the complete analytical evidence
    package for the AI Insights Agent.

    Includes statistical analysis, business
    opportunities and hypothetical financial
    improvement scenarios.
    """

    # ==========================================
    # BUSINESS OPPORTUNITY EVIDENCE
    # ==========================================

    opportunity_evidence = (
        build_business_opportunity_evidence(
            dataframe=dataframe,
            dataset_profile=dataset_profile,
            blueprint=blueprint,
        )
    )

    # ======================================
    # FINANCIAL IMPACT EVIDENCE
    # ======================================

    financial_evidence = (
        build_financial_impact_evidence(
            opportunity_evidence=opportunity_evidence,
        )
    )

    # ======================================
    # COMPLETE EVIDENCE PACKAGE
    # ======================================

    return {

        "dashboard_title": blueprint.title,

        "business_domain": blueprint.domain,

        "dataset_summary": {

            "evidence_id": "DATASET_1",

            "rows": len(dataframe),

            "columns": len(dataframe.columns),

            "missing_values": int(
                dataframe.isna().sum().sum()
            ),

            "duplicate_rows": int(
                dataframe.duplicated().sum()
            ),

        },

        "kpi_evidence": build_kpi_evidence(
            dataframe,
            blueprint,
        ),

        "statistical_evidence": (
            build_statistical_evidence(
                dataframe,
                dataset_profile,
            )
        ),

        "anomaly_evidence": (
            build_anomaly_evidence(
                dataframe,
                dataset_profile,
            )
        ),

        "relationship_evidence": (
            build_relationship_evidence(
                dataframe,
                dataset_profile,
            )
        ),

        "chart_evidence": (
            build_chart_evidence(
                dataframe,
                blueprint,
                dataset_profile,
            )
        ),

        "business_opportunity_evidence": (
            opportunity_evidence
        ),

        "financial_impact_evidence": (
            financial_evidence
        ),

    }

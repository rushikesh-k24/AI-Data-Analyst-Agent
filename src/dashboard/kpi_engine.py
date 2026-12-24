"""
KPI Detection Engine

This module automatically detects:

• Measures
• Dimensions
• Date Columns
• Identifier Columns
• KPI Candidates

The output of this engine will be used by:

- KPI Cards
- Dashboard Builder
- Chart Engine
- Filter Engine
- AI Insight Engine
"""

from __future__ import annotations

from typing import Any


def detect_kpis(
    column_metadata: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Detect dashboard KPIs from the
    Column Intelligence metadata.
    """

    measures: list[str] = []
    dimensions: list[str] = []
    dates: list[str] = []
    identifiers: list[str] = []
    dashboard_type = "general"
    primary_measure = None
    primary_dimension = None
    primary_date = None

    for column, metadata in column_metadata.items():

        semantic = metadata.get(
            "semantic_type",
            "UNKNOWN",
        )

        if semantic in {
            "CURRENCY",
            "QUANTITY",
            "NUMERIC_MEASURE",
        }:
            measures.append(column)

        elif semantic in {
            "CATEGORY",
            "TEXT",
            "LOCATION",
            "BOOLEAN",
        }:
            dimensions.append(column)

        elif semantic == "DATETIME":
            dates.append(column)

        elif semantic == "IDENTIFIER":
            identifiers.append(column)

    if measures:
        primary_measure = measures[0]

    if dimensions:
        primary_dimension = dimensions[0]

    if dates:
        primary_date = dates[0]

    column_names = {
        column.lower()
        for column in column_metadata
    }

    if {
        "sales",
        "profit",
    } & column_names:
        dashboard_type = "sales"

    elif {
        "salary",
        "department",
        "employee id",
    } & column_names:
        dashboard_type = "hr"

    elif {
        "expense",
        "revenue",
        "budget",
    } & column_names:
        dashboard_type = "finance"

    elif {
        "campaign",
        "ctr",
        "conversion",
    } & column_names:
        dashboard_type = "marketing"

    elif {
        "patient",
        "diagnosis",
        "doctor",
    } & column_names:
        dashboard_type = "healthcare"


    return {
        "measures": measures,
        "dimensions": dimensions,
        "dates": dates,
        "identifiers": identifiers,
        "primary_measure": primary_measure,
        "primary_dimension": primary_dimension,
        "primary_date": primary_date,
        "dashboard_type": dashboard_type,
    }

import pandas as pd
import math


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


def calculate_kpi(
    dataframe: pd.DataFrame,
    column: str,
    aggregation: str,
):
    """
    Execute a KPI calculation selected by AI.

    No business-specific KPI selection is performed.
    """

    aggregation = aggregation.strip().lower()

    # Validate column
    if column not in dataframe.columns:
        raise ValueError(
            f"Column '{column}' does not exist."
        )

    # Validate aggregation
    if aggregation not in SUPPORTED_AGGREGATIONS:
        raise ValueError(
            f"Unsupported aggregation: {aggregation}"
        )

    series = dataframe[column]

    # Non-numeric calculations
    if aggregation == "count":
        return int(series.count())

    if aggregation == "nunique":
        return int(series.nunique())

    # Validate numeric data
    numeric_series = pd.to_numeric(
        series,
        errors="coerce",
    )

    invalid_values = (
        series.notna() & numeric_series.isna()
    )

    if invalid_values.any():
        raise ValueError(
            f"Column '{column}' contains non-numeric values."
        )

    numeric_series = numeric_series.dropna()

    if numeric_series.empty:
        return None

    # Execute AI-selected calculation
    operations = {
        "sum": numeric_series.sum,
        "mean": numeric_series.mean,
        "median": numeric_series.median,
        "min": numeric_series.min,
        "max": numeric_series.max,
        "std": numeric_series.std,
        "var": numeric_series.var,
    }

    result = operations[aggregation]()

    if pd.isna(result):
        return None

    result = float(result)

    if not math.isfinite(result):
        return None

    return result

def calculate_advanced_kpi(
    dataframe: pd.DataFrame,
    kpi,
):
    """
    Execute basic, ratio and percentage
    calculations selected by AI.
    """

    primary_value = calculate_kpi(
        dataframe=dataframe,
        column=kpi.column,
        aggregation=kpi.aggregation,
    )

    if primary_value is None:
        return None

    if kpi.calculation_type == "basic":
        return primary_value

    if kpi.calculation_type not in {
        "ratio", "percentage"
    }:
        raise ValueError(
            "Unsupported calculation type."
        )

    if not kpi.secondary_column:
        raise ValueError(
            "Secondary column is required."
        )

    if not kpi.secondary_aggregation:
        raise ValueError(
            "Secondary aggregation is required."
        )

    secondary_value = calculate_kpi(
        dataframe=dataframe,
        column=kpi.secondary_column,
        aggregation=kpi.secondary_aggregation,
    )

    if secondary_value is None:
        return None

    if secondary_value == 0:
        return None

    result = primary_value / secondary_value

    if kpi.calculation_type == "percentage":
        result *= 100

    if not math.isfinite(result):
        return None

    return result

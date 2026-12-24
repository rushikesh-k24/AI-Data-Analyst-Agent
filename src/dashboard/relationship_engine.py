"""
Relationship Intelligence Engine

This module detects relationships
between columns in a dataset.

These relationships are later used
to recommend charts automatically.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

TREND_CONFIDENCE = 0.95
COMPARISON_CONFIDENCE = 0.90
CORRELATION_CONFIDENCE = 0.90
GEOGRAPHICAL_CONFIDENCE = 0.95
DISTRIBUTION_CONFIDENCE = 0.88
RANKING_CONFIDENCE = 0.87
COMPOSITION_CONFIDENCE = 0.90
HIERARCHY_CONFIDENCE = 0.92

from .chart_models import ChartRecommendation, ChartType


def detect_relationships(
    dataframe: pd.DataFrame,
    column_metadata: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Detect relationships between columns.
    """

    relationships: list[dict[str, Any]] = []

    measures = []
    dimensions = []
    dates = []

    for column, metadata in column_metadata.items():

        semantic = metadata.get(
            "semantic_type",
            "UNKNOWN",
        )

        if semantic in {
            "CURRENCY",
            "NUMERIC_MEASURE",
            "QUANTITY",
        }:

            measures.append(column)

        elif semantic in {
            "CATEGORY",
            "TEXT",
            "BOOLEAN",
            "LOCATION",
        }:

            dimensions.append(column)

        elif semantic == "DATETIME":

            dates.append(column)

    for date in dates:

        for measure in measures:

            relationships.append(
                {
                    "relationship": "trend",

                    "title": f"{measure.replace('_', ' ').title()} Trend",

                    "x": date,

                    "y": measure,

                    "recommended_chart": "line",

                    "aggregation": "sum",

                    "confidence": TREND_CONFIDENCE,
                }
            )

    for dimension in dimensions:

        for measure in measures:

            relationships.append(
                {
                    "relationship": "comparison",

                    "title": (
                        f"{measure.replace('_', ' ').title()} "
                        f"by "
                        f"{dimension.replace('_', ' ').title()}"
                    ),

                    "x": dimension,

                    "y": measure,

                    "recommended_chart": "bar",

                    "aggregation": "sum",

                    "confidence": COMPARISON_CONFIDENCE,
                }
            )

    for i in range(len(measures)):

        for j in range(i + 1, len(measures)):

            relationships.append(
                {
                    "relationship": "correlation",

                    "title": (
                        f"{measures[i].replace('_', ' ').title()} "
                        f"vs "
                        f"{measures[j].replace('_', ' ').title()}"
                    ),

                    "x": measures[i],

                    "y": measures[j],

                    "recommended_chart": "scatter",

                    "aggregation": None,

                    "confidence": CORRELATION_CONFIDENCE,
                }
            )

    for dimension in dimensions:
        if dimension.lower() in {
            "city",
            "state",
            "country",
            "region",
            "location",
            "address",
        }:
            for measure in measures:
                relationships.append(
                    {
                        "relationship": "geographical",

                        "title": (
                            f"{measure.replace('_', ' ').title()} "
                            f"by "
                            f"{dimension.replace('_', ' ').title()}"
                        ),

                        "x": dimension,

                        "y": measure,

                        "recommended_chart": "map",

                        "aggregation": "sum",

                        "confidence": GEOGRAPHICAL_CONFIDENCE,
                    }
                )

    # Distribution block at top level
    for measure in measures:
        relationships.append(
            {
                "relationship": "distribution",

                "title": (
                    f"Distribution of "
                    f"{measure.replace('_', ' ').title()}"
                ),

                "x": measure,

                "recommended_chart": "histogram",

                "aggregation": None,

                "confidence": DISTRIBUTION_CONFIDENCE,
            }
        )

    # Ranking block at top level
    for dimension in dimensions:
        for measure in measures:
            relationships.append(
                {
                    "relationship": "ranking",

                    "title": (
                        f"Top "
                        f"{measure.replace('_', ' ').title()} "
                        f"by "
                        f"{dimension.replace('_', ' ').title()}"
                    ),

                    "x": dimension,

                    "y": measure,

                    "recommended_chart": "horizontal_bar",

                    "aggregation": "sum",

                    "confidence": RANKING_CONFIDENCE,
                }
            )

    # Composition block at top level
    for dimension in dimensions:
        unique_values = dataframe[dimension].nunique(dropna=True)
        if unique_values <= 10:
            for measure in measures:
                relationships.append(
                    {
                        "relationship": "composition",

                        "title": (
                            f"{measure.replace('_', ' ').title()} "
                            f"Composition"
                        ),

                        "x": dimension,

                        "y": measure,

                        "recommended_chart": "pie",

                        "aggregation": "sum",

                        "confidence": COMPOSITION_CONFIDENCE,
                    }
                )

    # Hierarchy detection block at top level, after all composition relationships
    hierarchy_columns = []
    hierarchy_keywords = [
        "country",
        "state",
        "city",
        "category",
        "subcategory",
        "product",
    ]
    for keyword in hierarchy_keywords:
        for column in dimensions:
            if keyword in column.lower():
                if column not in hierarchy_columns:

                    hierarchy_columns.append(column)

    if len(hierarchy_columns) >= 2:
        relationships.append(
            {
                "relationship": "hierarchy",

                "title": "Hierarchy Overview",

                "levels": hierarchy_columns,

                "recommended_chart": "treemap",

                "aggregation": None,

                "confidence": HIERARCHY_CONFIDENCE,
            }
        )

    return relationships

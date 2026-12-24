"""
Enhanced Dataset Profiler.

Provides statistical, semantic and analytical
context to AI planning agents.
"""

from __future__ import annotations

from typing import Any

import math
import pandas as pd


def safe_number(value):
    """
    Convert statistical values into
    JSON-compatible numbers.
    """

    if pd.isna(value):
        return None

    value = float(value)

    if not math.isfinite(value):
        return None

    return round(value, 4)


def build_dataset_profile(
    dataframe,
    metadata: dict[str, dict[str, Any]],
    relationships: list[dict[str, Any]],
) -> dict[str, Any]:

    """
    Generate an analytical dataset profile
    for AI-driven dashboard planning.
    """

    profile = {
        "dataset_summary": {
            "rows": len(dataframe),
            "columns": len(dataframe.columns),
            "numeric_columns": 0,
            "categorical_columns": 0,
            "datetime_columns": 0,
        },

        "candidate_measures": [],
        "candidate_dimensions": [],
        "currency_columns": [],
        "location_columns": [],
        "datetime_columns": [],
        "identifier_columns": [],
        "column_profiles": {},
        "relationships": relationships,
        "semantic_types": {},
        "numeric_correlations": [],
        "constant_columns": [],
        "boolean_columns": [],
        "empty_columns": [],
        "analytical_opportunities": {},
    }

    numeric_data = {}

    for column in dataframe.columns:

        series = dataframe[column]

        info = metadata.get(column, {})

        semantic_type = info.get(
            "semantic_type",
            "UNKNOWN",
        )

        non_null = series.dropna()

        unique_count = int(series.nunique())

        missing_count = int(series.isna().sum())

        missing_percentage = (
            missing_count / len(series) * 100
            if len(series) else 0
        )

        # Check actual numerical compatibility

        converted = pd.to_numeric(
            non_null,
            errors="coerce",
        )

        # Detect temporal compatibility

        is_datetime = (
            pd.api.types.is_datetime64_any_dtype(series)
        )

        datetime_values = None

        if is_datetime or semantic_type == "DATETIME":

            datetime_values = pd.to_datetime(
                non_null,
                errors="coerce",
                format="mixed",
                utc=True,
            )

            is_datetime = bool(
                len(non_null) > 0
                and datetime_values.notna().all()
            )

        # Detect boolean compatibility

        is_boolean = (
            pd.api.types.is_bool_dtype(series)
            or semantic_type == "BOOLEAN"
        )

        # Detect constant and empty columns

        is_constant = unique_count == 1
        is_empty = unique_count == 0

        if is_constant:
            profile["constant_columns"].append(column)

        if is_empty:
            profile["empty_columns"].append(column)

        if is_boolean:
            profile["boolean_columns"].append(column)

        is_numeric = bool(
            len(non_null) > 0
            and converted.notna().all()
            and converted.map(math.isfinite).all()
            and not is_datetime
            and not is_boolean
        )

        numeric_conversion_rate = (
            converted.notna().mean() * 100
            if len(non_null) else 0
        )

        cardinality_ratio = (
            unique_count / len(non_null)
            if len(non_null) else 0
        )

        profile["semantic_types"][column] = (
            semantic_type
        )

        # Build detailed column context

        column_profile = {
            "data_type": str(series.dtype),

            "semantic_type": semantic_type,

            "unique_count": unique_count,

            "missing_count": missing_count,

            "missing_percentage": round(
                missing_percentage, 2
            ),

            "cardinality_ratio": round(
                cardinality_ratio, 4
            ),

            "numeric_compatible": is_numeric,

            "datetime_compatible": is_datetime,

            "is_constant": is_constant,

            "is_empty": is_empty,

            "is_boolean": is_boolean,

            "analytically_useful": bool(
                not is_constant
                and not is_empty
                and semantic_type != "IDENTIFIER"
            ),

            "numeric_conversion_rate": round(
                float(numeric_conversion_rate), 2
            ),

            "sample_values": [
                str(value)[:100]
                for value in non_null.unique()[:5]
            ],

            "supported_aggregations": [
                "count",
                "nunique",
            ],
        }

        # Identify numerical measures

        if is_numeric:

            profile["dataset_summary"][
                "numeric_columns"
            ] += 1

            column_profile["statistics"] = {
                "min": safe_number(converted.min()),
                "max": safe_number(converted.max()),
                "mean": safe_number(converted.mean()),
                "median": safe_number(converted.median()),
                "std": safe_number(converted.std()),
                "sum": safe_number(converted.sum()),
                "q1": safe_number(converted.quantile(0.25)),
                "q3": safe_number(converted.quantile(0.75)),
            }

            if semantic_type != "IDENTIFIER":

                if not is_constant and not is_empty:

                    profile["candidate_measures"].append(
                        column
                    )

                column_profile[
                    "supported_aggregations"
                ].extend([
                    "sum",
                    "mean",
                    "median",
                    "min",
                    "max",
                    "std",
                    "var",
                ])

                numeric_data[column] = pd.to_numeric(
                    series,
                    errors="coerce",
                )

        # Identify temporal columns

        elif is_datetime:

            profile["datetime_columns"].append(column)

            profile["dataset_summary"][
                "datetime_columns"
            ] += 1

            if datetime_values is not None and not datetime_values.empty:

                column_profile["date_range"] = {
                    "start": str(datetime_values.min()),
                    "end": str(datetime_values.max()),
                }

        # Identify categorical dimensions

        else:

            profile["dataset_summary"][
                "categorical_columns"
            ] += 1

            if (
                semantic_type != "IDENTIFIER"
                and not is_constant
                and not is_empty
            ):

                profile["candidate_dimensions"].append(
                    column
                )
            top_values = non_null.value_counts().head(5)

            column_profile["top_values"] = [
                {
                    "value": str(value)[:100],
                    "count": int(count),
                }
                for value, count in top_values.items()
            ]

        # Preserve semantic information

        if semantic_type == "IDENTIFIER":

            profile["identifier_columns"].append(column)

        if semantic_type == "CURRENCY":

            profile["currency_columns"].append(column)

        if semantic_type == "LOCATION":

            profile["location_columns"].append(column)

        profile["column_profiles"][column] = (
            column_profile
        )

    # Identify numerical relationships

    if len(numeric_data) >= 2:

        numeric_df = pd.DataFrame(numeric_data)

        correlation_matrix = numeric_df.corr(
            min_periods=3
        )

        correlations = []

        columns = correlation_matrix.columns

        for i, first_column in enumerate(columns):

            for second_column in columns[i + 1:]:

                correlation = safe_number(
                    correlation_matrix.loc[
                        first_column,
                        second_column,
                    ]
                )

                if correlation is not None:

                    correlations.append({
                        "column_1": first_column,
                        "column_2": second_column,
                        "correlation": correlation,
                    })

        correlations.sort(
            key=lambda item: abs(item["correlation"]),
            reverse=True,
        )

        profile["numeric_correlations"] = (
            correlations[:10]
        )

    # =====================================
    # ANALYTICAL OPPORTUNITY DETECTION
    # =====================================

    measures = profile["candidate_measures"]

    dimensions = profile["candidate_dimensions"]

    temporal_columns = [
        column
        for column in profile["datetime_columns"]
        if profile["column_profiles"][column]["unique_count"] > 1
        and column not in profile["identifier_columns"]
    ]

    profile["analytical_opportunities"] = {

        "summary_analysis": bool(measures),

        "distribution_analysis": bool(measures),

        "comparative_analysis": bool(
            dimensions and measures
        ),

        "temporal_analysis": bool(
            temporal_columns and measures
        ),

        "relationship_analysis": bool(
            len(measures) >= 2
        ),

        "composition_analysis": any(
            2 <= profile["column_profiles"][column]["unique_count"] <= 15
            for column in dimensions
        ),

        "available_measures": measures,

        "available_dimensions": dimensions,

        "available_temporal_columns": temporal_columns,

        "excluded_constant_columns": (
            profile["constant_columns"]
        ),
    }

    return profile

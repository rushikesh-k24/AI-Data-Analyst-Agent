import pandas as pd

from typing import Any
from src.intelligence.semantic_detector import detect_semantic_type


def analyze_columns(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """
    Analyze every column and return metadata that can be reused 
    across the application.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataset.
    
    Returns
    -------
    dict
        Dictionary containing metadata for each column.
    """

    column_metadata: dict[str, dict[str, Any]] = {}

    for column in df.columns:

        column_data = df[column]
        semantic_result = detect_semantic_type(
            column,
            column_data,
        )
        semantic_type = semantic_result["semantic_type"]
        confidence = semantic_result["confidence"]

        # ------------------------------------------
        # Detect the physical data type
        # ------------------------------------------

        if pd.api.types.is_numeric_dtype(column_data):

            detected_type = "numeric"

        elif pd.api.types.is_datetime64_any_dtype(column_data):

            detected_type = "datetime"

        elif pd.api.types.is_bool_dtype(column_data):

            detected_type = "boolean"

        else:

            # Try to identify numeric values stored as text
            sample = (
                column_data.dropna()
                .astype(str)
                .str.strip()
                .head(100)
            )

            numeric_matches = sample.str.replace(
                r"[^0-9.\-]",
                "",
                regex=True,
            )

            numeric_ratio = pd.to_numeric(
                numeric_matches,
                errors="coerce",
            ).notna().mean()

            if numeric_ratio >= 0.80:

                detected_type = "numeric"

            else:

                detected_type = "text"

        if semantic_type == "UNKNOWN":

            if detected_type == "numeric":

                # Numeric columns are generally measurements,
                # unless the column name suggests money.
                if any(
                    word in column.lower()
                    for word in (
                        "price",
                        "cost",
                        "amount",
                        "salary",
                        "income",
                        "profit",
                        "revenue",
                    )
                ):
                    semantic_type = "CURRENCY"
                else:
                    semantic_type = "QUANTITY"

                confidence = 75.0

            elif detected_type == "datetime":

                semantic_type = "DATETIME"
                confidence = 75.0

            elif detected_type == "boolean":

                semantic_type = "BOOLEAN"
                confidence = 75.0

            else:

                unique_ratio = (
                    column_data.nunique(dropna=True)
                    / max(column_data.dropna().shape[0], 1)
                )

                if unique_ratio < 0.10:
                    semantic_type = "CATEGORY"
                else:
                    semantic_type = "TEXT"

                confidence = 75.0

        column_metadata[column] = {
            "technical_dtype": str(column_data.dtype),

            "detected_dtype": detected_type,

            "semantic_type": semantic_type,

            "confidence": confidence,

            "reasons": semantic_result.get("reasons", []),

            "suggested_cleaning": semantic_result.get(
                "suggested_cleaning",
                [],
            ),

            "total_values": len(column_data),

            "missing_values": int(column_data.isnull().sum()),

            "missing_percentage": round(
                (column_data.isnull().sum() / max(len(column_data), 1)) * 100,2,
            ),

            "unique_values": int(column_data.nunique()),

            "unique_percentage": round(
                (column_data.nunique() / max(len(column_data), 1)) * 100,
                2,
            ),

            "sample_values": [
                str(value)
                for value in column_data.dropna().head(5).tolist()
            ]
        }

    return column_metadata

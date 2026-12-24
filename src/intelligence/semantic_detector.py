import pandas as pd
import re
import numpy as np

from typing import Any
def build_column_profile(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """Build an AI-friendly profile describing the column."""

    valid = column_data.dropna()

    profile = {
        "column_name": column_name,
        "dtype": str(column_data.dtype),
        "rows": int(len(column_data)),
        "missing": int(column_data.isna().sum()),
        "missing_ratio": float(
            column_data.isna().mean()
        ),
        "unique": int(valid.nunique()),
        "unique_ratio": float(unique_ratio(column_data)),
        "is_numeric": is_numeric(column_data),
        "is_text": is_text(column_data),
        "sample_values": valid.astype(str).head(10).tolist(),
    }

    if profile["is_numeric"] and not valid.empty:
        profile.update({
            "min": float(valid.min()),
            "max": float(valid.max()),
            "mean": float(valid.mean()),
            "median": float(valid.median()),
            "std": float(valid.std()) if len(valid) > 1 else 0.0,
            "integer_ratio": float((valid % 1 == 0).mean()) if np.issubdtype(valid.dtype, np.number) else 0.0,
        })

    return profile


from .semantic_concepts import get_concepts
from .embedding_engine import find_best_semantic_match

SEMANTIC_TYPES = {
    "IDENTIFIER",
    "NUMERIC_MEASURE",
    "BOOLEAN",
    "DATETIME",
    "CATEGORY",
    "EMAIL",
    "PHONE",
    "URL",
    "PERCENTAGE",
    "QUANTITY",
    "CURRENCY",
    "LOCATION",
    "PERSON_NAME",
    "PRODUCT_NAME",
    "ORGANIZATION",
    "FREE_TEXT",
    "UNKNOWN",
}


IDENTIFIER_NAME_SCORE = 40
IDENTIFIER_UNIQUE_SCORE = 30
HIGH_UNIQUE_RATIO = 0.95
IDENTIFIER_THRESHOLD = 70

EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
EMAIL_THRESHOLD = 80
CURRENCY_NAME_SCORE = 40

CATEGORY_THRESHOLD = 60
QUANTITY_THRESHOLD = 60
BOOLEAN_THRESHOLD = 60

DATE_THRESHOLD = 60
LOCATION_THRESHOLD = 60
PERSON_THRESHOLD = 60
TEXT_THRESHOLD = 60

PHONE_PATTERN = (
    r"^\+?[1-9][0-9\s]{9,14}$"
)

URL_PATTERN = (
    r"^(https?:\/\/)?"
    r"(www\.)?"
    r"[a-zA-Z0-9-]+\.[a-zA-Z]{2,}"
)

PHONE_THRESHOLD = 80
URL_THRESHOLD = 80
PERCENTAGE_THRESHOLD = 60
NUMERIC_MEASURE_THRESHOLD = 60

DEFAULT_SAMPLE_SIZE = 100

HIGH_CONFIDENCE = 90
MEDIUM_CONFIDENCE = 70
LOW_CONFIDENCE = 60

# Hybrid semantic detection thresholds
RULE_ENGINE_THRESHOLD = 70
EMBEDDING_ENGINE_THRESHOLD = 60

def score_identifier(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column is an identifier.
    """

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(keyword in column_name_lower
           for keyword in get_concepts("IDENTIFIER")
           ):
        score += IDENTIFIER_NAME_SCORE
        add_reason(
            reasons,
            True,
            "Column name suggests an identifier.",
        )

    valid_data = get_valid_data(column_data)

    if valid_data.empty:
        return {
            "score": score,
            "reasons": reasons,
        }

    ratio = unique_ratio(column_data)

    if ratio >= HIGH_UNIQUE_RATIO:
        score += IDENTIFIER_UNIQUE_SCORE
        add_reason(
            reasons,
            True,
            "Most values are unique.",
        )

    sample = get_sample(column_data)

    alpha_numeric = sample.apply(
        lambda value: (
            any(c.isalpha() for c in value)
            and any(c.isdigit() for c in value)
        )
    ).mean()

    if alpha_numeric >= 0.50:
        score += 30
        add_reason(
            reasons,
            True,
            "Values contain both letters and digits.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }


def get_valid_data(column_data: pd.Series) -> pd.Series:
    """
    Return a Series with missing values removed.
    """
    return column_data.dropna()


def get_sample(column_data: pd.Series,
               sample_size: int = DEFAULT_SAMPLE_SIZE) -> pd.Series:
    """
    Return a cleaned string sample from the column.
    """
    return (
        get_valid_data(column_data)
        .astype(str)
        .head(sample_size)
    )

def get_lower_sample(
    column_data: pd.Series,
    sample_size: int = DEFAULT_SAMPLE_SIZE,
) -> list[str]:
    """
    Return lowercase string values from the sample.
    """

    return (
        get_sample(
            column_data,
            sample_size,
        )
        .str.lower()
        .tolist()
    )


def unique_ratio(column_data: pd.Series) -> float:
    """
    Calculate the ratio of unique non-null values.
    """
    valid = get_valid_data(column_data)

    if valid.empty:
        return 0.0

    return valid.nunique() / len(valid)


def is_numeric(column_data: pd.Series) -> bool:
    """
    Check whether the column is numeric.
    """
    return pd.api.types.is_numeric_dtype(column_data)


def is_text(column_data: pd.Series) -> bool:
    """
    Check whether the column is text-like.
    """
    return (
        pd.api.types.is_object_dtype(column_data)
        or pd.api.types.is_string_dtype(column_data)
    )


def add_reason(
    reasons: list[str],
    condition: bool,
    message: str,
) -> None:
    """
    Append a reason only if the condition is True.
    """
    if condition:
        reasons.append(message)

def score_email(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column contains email addresses.
    """

    score = 0.0
    reasons: list[str] = []

    sample = get_sample(column_data, 30)

    if sample.empty:
        return {
            "score": score,
            "reasons": reasons,
        }

    matches = sample.str.match(
        EMAIL_PATTERN,
        na=False,
    )

    if matches.mean() >= 0.80:
        score += EMAIL_THRESHOLD

        add_reason(
            reasons,
            True,
            "Most sampled values match the email format.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }



def score_currency(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column contains monetary values.
    """

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(
        keyword in column_name_lower
        for keyword in get_concepts("CURRENCY")
    ):
        score += CURRENCY_NAME_SCORE

        add_reason(
            reasons,
            True,
            "Column name suggests monetary values.",
        )

    if is_numeric(column_data):

        score += 20

        add_reason(
            reasons,
            True,
            "Column contains numeric values.",
        )

        valid = get_valid_data(column_data)

        if not valid.empty:

            if valid.max() > 100:

                score += 10

                add_reason(
                    reasons,
                    True,
                    "Numeric range is consistent with monetary values.",
                )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_category(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column is categorical.
    """

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(
        keyword in column_name_lower
        for keyword in get_concepts("CATEGORY")
    ):
        score += 30

        add_reason(
            reasons,
            True,
            "Column name suggests categorical values.",
        )

    if is_text(column_data):

        ratio = unique_ratio(column_data)

        if 0.01 <= ratio <= 0.25:

            score += 30

            add_reason(
                reasons,
                True,
                "Unique ratio is typical for categorical data.",
            )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_quantity(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column contains quantity values.
    """

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(
        keyword in column_name_lower
        for keyword in get_concepts("QUANTITY")
    ):
        score += 30

        add_reason(
            reasons,
            True,
            "Column name suggests quantity values.",
        )

    if is_numeric(column_data):

        valid = get_valid_data(column_data)

        if not valid.empty:

            sample = valid.head(DEFAULT_SAMPLE_SIZE)

            if sample.apply(
                lambda value: float(value).is_integer()
            ).all():

                score += 20

                add_reason(
                    reasons,
                    True,
                    "Values are whole numbers.",
                )

            if valid.nunique() <= 100:

                score += 10

                add_reason(
                    reasons,
                    True,
                    "Numeric values have low cardinality.",
                )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_boolean(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Calculate how likely a column contains boolean values.
    """

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(
        keyword in column_name_lower
        for keyword in get_concepts("BOOLEAN")
    ):
        score += 30

        add_reason(
            reasons,
            True,
            "Column name suggests boolean values.",
        )

    valid_data = get_valid_data(column_data)

    if valid_data.empty:
        return {
            "score": score,
            "reasons": reasons,
        }

    values = {
        str(value).strip().lower()
        for value in valid_data.unique()
    }

    boolean_values = {
        "0",
        "1",
        "true",
        "false",
        "yes",
        "no",
        "y",
        "n",
        "t",
        "f",
    }

    if values.issubset(boolean_values):
        score += 40

        add_reason(
            reasons,
            True,
            "Column contains boolean-like values.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_datetime(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    column_name_lower = column_name.lower()

    if any(keyword in column_name_lower for keyword in get_concepts("DATETIME")):
        score += 40

        add_reason(
            reasons,
            True,
            "Column name suggests date/time values.",
        )

    valid = get_valid_data(column_data)

    if not valid.empty:

        converted = pd.to_datetime(
            valid,
            errors="coerce",
        )

        if is_numeric(column_data):
            return {
                "score": score,
                "reasons": reasons,
            }

        if converted.notna().mean() >= 0.80:

            score += 40

            add_reason(
                reasons,
                True,
                "Most values are valid dates.",
            )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_location(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    name = column_name.lower()

    if any(
        keyword in name
        for keyword in get_concepts("LOCATION")
    ):

        score += 50

        add_reason(
            reasons,
            True,
            "Column name suggests location information.",
        )

    location_words = {
        "india",
        "usa",
        "uk",
        "canada",
        "australia",
        "maharashtra",
        "gujarat",
        "delhi",
        "mumbai",
        "pune",
        "bangalore",
        "hyderabad",
        "chennai",
        "kolkata",
        "california",
        "texas",
        "new york",
    }

    sample = get_lower_sample(column_data)

    matches = sum(
        value in location_words
        for value in sample
    )

    if sample:

        ratio = matches / len(sample)

        if ratio >= 0.30:

            score += 30

            add_reason(
                reasons,
                True,
                "Sample values look like locations.",
            )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_person(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    name = column_name.lower()

    if any(keyword in name for keyword in get_concepts("PRODUCT_NAME")):

        return {
            "score": 0.0,
            "reasons": [],
        }

    if any(keyword in name for keyword in get_concepts("ORGANIZATION")):

        return {
            "score": 0.0,
            "reasons": [],
        }

    if any(
        keyword in name
        for keyword in get_concepts("PERSON_NAME")
    ):

        score += 40

        add_reason(
            reasons,
            True,
            "Column name suggests person information.",
        )

    sample = get_sample(column_data, 30)

    if sample.empty:
        return {
            "score": score,
            "reasons": reasons,
        }

    sample = sample.astype(str).str.strip()


    person_pattern = re.compile(
        r"^[A-Z][a-z]+(?:\s[A-Z][a-z]+)+$"
    )

    matches = sample.apply(
        lambda value: bool(person_pattern.match(value))
    ).mean()

    if matches >= 0.60:

        score += 40

        add_reason(
            reasons,
            True,
            "Sample values resemble person names.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }

def score_free_text(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    if any(
        keyword in column_name.lower()
        for keyword in get_concepts("FREE_TEXT")
    ):

        score += 60

        add_reason(
            reasons,
            True,
            "Column likely contains descriptive text.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_product(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    if any(
        keyword in column_name.lower()
        for keyword in get_concepts("PRODUCT_NAME")
    ):

        score += 50

        add_reason(
            reasons,
            True,
            "Column name suggests product information.",
        )

    sample = get_lower_sample(column_data)

    product_words = {
        "chair",
        "table",
        "printer",
        "laptop",
        "phone",
        "monitor",
        "desk",
        "sofa",
        "bed",
        "cabinet",
    }

    matches = sum(
        any(
            word in value
            for word in product_words
        )
        for value in sample
    )

    if sample:

        ratio = matches / len(sample)

        if ratio >= 0.30:

            score += 30

            add_reason(
                reasons,
                True,
                "Sample values resemble products.",
            )

    return {
        "score": score,
        "reasons": reasons,
    }

def score_organization(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    if any(
        keyword in column_name.lower()
        for keyword in get_concepts("ORGANIZATION")
    ):

        score += 50

        add_reason(
            reasons,
            True,
            "Column name suggests organization information.",
        )

    sample = get_lower_sample(column_data)

    organization_words = {
        "ltd",
        "limited",
        "inc",
        "corp",
        "corporation",
        "university",
        "hospital",
        "school",
        "bank",
        "company",
    }

    matches = sum(
        any(
            word in value
            for word in organization_words
        )
        for value in sample
    )

    if sample:

        ratio = matches / len(sample)

        if ratio >= 0.30:

            score += 30

            add_reason(
                reasons,
                True,
                "Sample values resemble organizations.",
            )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_phone(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    sample = get_sample(column_data, 50)

    if sample.empty:

        return {
            "score": score,
            "reasons": reasons,
        }

    matches = sample.str.match(
        PHONE_PATTERN,
        na=False,
    )

    if matches.mean() >= 0.80:

        score += PHONE_THRESHOLD

        add_reason(
            reasons,
            True,
            "Most values match phone numbers.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_url(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    sample = get_sample(column_data, 30)

    if sample.empty:

        return {
            "score": score,
            "reasons": reasons,
        }

    matches = sample.str.match(
        URL_PATTERN,
        na=False,
    )

    if matches.mean() >= 0.70:

        score += URL_THRESHOLD

        add_reason(
            reasons,
            True,
            "Most values match URLs.",
        )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_percentage(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    name = column_name.lower()

    if any(
        keyword in name
        for keyword in {
            "percent",
            "percentage",
            "rate",
            "ratio",
            "discount",
            "margin",
        }
    ):

        score += 40

        add_reason(
            reasons,
            True,
            "Column name suggests percentage values.",
        )

    if is_numeric(column_data):

        valid = get_valid_data(column_data)

        if not valid.empty:

            if valid.between(0, 1).mean() >= 0.80:

                score += 30

                add_reason(
                    reasons,
                    True,
                    "Most values lie between 0 and 1.",
                )

            elif valid.between(0, 100).mean() >= 0.80:

                score += 20

                add_reason(
                    reasons,
                    True,
                    "Most values lie between 0 and 100.",
                )

    return {
        "score": score,
        "reasons": reasons,
    }


def score_numeric_measure(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:

    score = 0.0
    reasons: list[str] = []

    if is_numeric(column_data):

        score += 40

        add_reason(
            reasons,
            True,
            "Numeric column detected.",
        )

        valid = get_valid_data(column_data)

        if not valid.empty:

            if valid.nunique() > 100:

                score += 20

                add_reason(
                    reasons,
                    True,
                    "High numeric variability detected.",
                )

    return {
        "score": score,
        "reasons": reasons,
    }


def detect_semantic_type(
    column_name: str,
    column_data: pd.Series,
) -> dict[str, Any]:
    """
    Detect the semantic meaning of a column.
    """
    column_profile = build_column_profile(
        column_name,
        column_data,
    )

    detector_results = {
        "EMAIL": score_email(column_name, column_data),
        "IDENTIFIER": score_identifier(column_name, column_data),
        "DATETIME": score_datetime(column_name, column_data),
        "PHONE": score_phone(column_name, column_data),
        "URL": score_url(column_name, column_data),
        "LOCATION": score_location(column_name, column_data),
        "PERSON_NAME": score_person(column_name, column_data),
        "PRODUCT_NAME": score_product(column_name, column_data),
        "ORGANIZATION": score_organization(column_name, column_data),
        "CATEGORY": score_category(column_name, column_data),
        "BOOLEAN": score_boolean(column_name, column_data),
        "PERCENTAGE": score_percentage(column_name, column_data),
        "QUANTITY": score_quantity(column_name, column_data),
        "CURRENCY": score_currency(column_name, column_data),
        "NUMERIC_MEASURE": score_numeric_measure(column_name, column_data),
        "FREE_TEXT": score_free_text(column_name, column_data),
    }

    cleaning_strategies = {
        "EMAIL": "leave_missing",
        "IDENTIFIER": "leave_missing",
        "DATETIME": "forward_fill",
        "PHONE": "leave_missing",
        "URL": "leave_missing",
        "LOCATION": "mode",
        "PERSON_NAME": "leave_missing",
        "PRODUCT_NAME": "leave_missing",
        "ORGANIZATION": "leave_missing",
        "CATEGORY": "mode",
        "BOOLEAN": "mode",
        "PERCENTAGE": "median",
        "QUANTITY": "median",
        "CURRENCY": "median",
        "NUMERIC_MEASURE": "median",
        "FREE_TEXT": "leave_missing",
    }

    best_type = "UNKNOWN"
    best_score = -1.0
    best_reasons: list[str] = []
    best_cleaning = None

    for semantic_type, result in detector_results.items():

        if (
            result["score"] > best_score
            or (
                semantic_type == "DATETIME"
                and best_type == "PHONE"
                and result["score"] == best_score
            )
        ):

            best_score = result["score"]
            best_type = semantic_type
            best_reasons = result["reasons"]
            best_cleaning = cleaning_strategies[semantic_type]

    # Only use embeddings when the rule engine is not confident.
    if best_score < RULE_ENGINE_THRESHOLD:

        embedding_result = find_best_semantic_match(
            column_name,
            column_profile,
        )

        if embedding_result["confidence"] >= EMBEDDING_ENGINE_THRESHOLD:

            semantic_type = embedding_result["semantic_type"]

            return {
                "semantic_type": semantic_type,
                "confidence": embedding_result["confidence"],
                "reasons": [
                    f"Rule confidence: {best_score:.0f}%",
                    f"Embedding matched '{embedding_result['matched_concept']}'.",
                    f"Embedding confidence: {embedding_result['confidence']:.2f}%",
                ],
                "suggested_cleaning": cleaning_strategies.get(
                    semantic_type,
                    None,
                ),
                "column_profile": column_profile,
            }

    if best_score < LOW_CONFIDENCE:

        return {
            "semantic_type": "UNKNOWN",
            "confidence": best_score,
            "reasons": best_reasons,
            "suggested_cleaning": None,
            "column_profile": column_profile,
        }

    return {
        "semantic_type": best_type,
        "confidence": best_score,
        "reasons": best_reasons,
        "suggested_cleaning": best_cleaning,
        "column_profile": column_profile,
    }

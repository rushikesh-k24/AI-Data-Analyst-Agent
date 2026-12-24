from typing import Any


def build_decision(
    *,
    approved: bool,
    semantic_type: str,
    confidence: float,
    strategy: str,
    reason: str,
    explanation: str,
    priority: str = "MEDIUM",
    manual_review: bool = False,
) -> dict[str, Any]:
    """
    Build a standardized cleaning decision.
    """

    return {
        "approved": approved,
        "semantic_type": semantic_type,
        "confidence": confidence,
        "strategy": strategy,
        "reason": reason,
        "explanation": explanation,
        "priority": priority,
        "manual_review": manual_review,
    }


def decide_cleaning_strategy(
    column_metadata: dict[str, Any],
) -> dict[str, Any]:
    """
    Decide how a column should be cleaned.
    """

    semantic_type = column_metadata.get("semantic_type")
    confidence = column_metadata.get("confidence", 0.0)


    if semantic_type == "IDENTIFIER":

        return build_decision(
            approved=False,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="leave_missing",
            reason="Identifier columns should not be modified.",
            explanation="Identifier columns are unique and should not be imputed or altered.",
            priority="HIGH",
        )

    if semantic_type == "NUMERIC_MEASURE":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="median",
            reason="Median is robust to outliers.",
            explanation="Median is less affected by extreme values and preserves data integrity for numeric measures.",
            priority="MEDIUM",
        )

    if semantic_type == "BOOLEAN":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="mode",
            reason="Boolean values should use the most frequent value.",
            explanation="Mode is suitable for boolean columns as it reflects the most common state.",
            priority="LOW",
        )

    if semantic_type == "CURRENCY":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="median",
            reason="Currency columns should use the median because it is robust to outliers.",
            explanation="Median is robust for currency columns, avoiding bias from outlier amounts.",
            priority="HIGH",
        )

    if semantic_type == "CATEGORY":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="mode",
            reason="Categorical columns should use the most frequent value.",
            explanation="Mode preserves the most common category and avoids introducing unlikely values.",
            priority="LOW",
        )

    if semantic_type == "EMAIL":

        return build_decision(
            approved=False,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="leave_missing",
            reason="Email addresses should not be guessed or automatically filled.",
            explanation="Email addresses are sensitive and unique; automatic imputation is not appropriate.",
            priority="HIGH",
            manual_review=True,
        )

    if semantic_type == "DATETIME":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="forward_fill",
            reason="Date columns are best filled using the previous valid value.",
            explanation="Forward fill maintains temporal consistency for datetime columns.",
            priority="MEDIUM",
        )

    if semantic_type == "PERCENTAGE":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="median",
            reason="Median preserves the distribution of percentage values.",
            explanation="Median is suitable for percentages, avoiding distortion by outliers.",
            priority="MEDIUM",
        )

    if semantic_type == "QUANTITY":

        return build_decision(
            approved=True,
            semantic_type=semantic_type,
            confidence=confidence,
            strategy="median",
            reason="Median is a safe choice for quantity values.",
            explanation="Median reduces the influence of outliers in quantity columns.",
            priority="MEDIUM",
        )

    return build_decision(
        approved=False,
        semantic_type=semantic_type or "UNKNOWN",
        confidence=confidence,
        strategy="manual_review",
        reason="Semantic type could not be determined.",
        explanation="The AI could not confidently classify this column. Manual review is recommended.",
        priority="HIGH",
        manual_review=True,
    )

"""
AI Insight Validator.

Validates evidence references in AI-generated
analytical reports.
"""

from __future__ import annotations

from typing import Any

from src.reporting.insight_models import AnalyticalReport


def collect_valid_evidence_ids(
    evidence: dict[str, Any],
) -> set[str]:

    valid_ids = set()

    for value in evidence.values():

        if isinstance(value, dict):

            entries = [value]

        elif isinstance(value, list):

            entries = value

        else:

            continue

        for entry in entries:

            if not isinstance(entry, dict):
                continue

            if "error" in entry:
                continue

            if "value" in entry and entry["value"] is None:
                continue

            evidence_id = entry.get("evidence_id")

            if evidence_id:

                valid_ids.add(evidence_id)

    return valid_ids


def validate_insight_report(
    report: AnalyticalReport,
    evidence: dict[str, Any],
) -> list[str]:

    errors = []

    valid_ids = collect_valid_evidence_ids(
        evidence
    )

    if not valid_ids:

        return [
            "No valid analytical evidence is available."
        ]

    def validate_references(
        references: list[str],
        section: str,
        required: bool = True,
    ):

        if required and not references:

            errors.append(
                f"{section} has no supporting evidence."
            )

            return

        invalid_ids = set(references) - valid_ids

        if invalid_ids:

            errors.append(
                f"{section} references invalid evidence: "
                f"{', '.join(sorted(invalid_ids))}"
            )

    # =====================================
    # EXECUTIVE SUMMARY
    # =====================================

    validate_references(
        report.summary_evidence_ids,
        "Executive summary",
    )

    # =====================================
    # KEY FINDINGS
    # =====================================

    for index, finding in enumerate(
        report.key_findings,
        start=1,
    ):

        validate_references(
            finding.evidence_ids,
            f"Finding {index}: {finding.title}",
        )

    # =====================================
    # RECOMMENDATIONS
    # =====================================

    for index, recommendation in enumerate(
        report.recommendations,
        start=1,
    ):

        validate_references(
            recommendation.evidence_ids,
            f"Recommendation {index}: "
            f"{recommendation.title}",
        )

    # =====================================
    # LIMITATIONS
    # =====================================

    for index, limitation in enumerate(
        report.limitations,
        start=1,
    ):

        validate_references(
            limitation.evidence_ids,
            f"Limitation {index}: "
            f"{limitation.title}",
            required=False,
        )

    # =====================================
    # REPORT QUALITY
    # =====================================

    if not report.key_findings:

        errors.append(
            "The report contains no analytical findings."
        )

    finding_titles = [
        finding.title.strip().casefold()
        for finding in report.key_findings
    ]

    if len(finding_titles) != len(set(finding_titles)):

        errors.append(
            "The report contains duplicate finding titles."
        )

    recommendation_titles = [

        recommendation.title.strip().casefold()

        for recommendation in report.recommendations

    ]

    if len(recommendation_titles) != len(
        set(recommendation_titles)
    ):

        errors.append(
            "The report contains duplicate "
            "recommendation titles."
        )

    return errors

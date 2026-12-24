"""
AI Analytical Report Renderer.

Displays AI-generated analytical reports
using Streamlit.

Contains no business-specific analysis.
"""

from __future__ import annotations

import streamlit as st

from src.reporting.insight_models import (
    AnalyticalReport,
)


# ==========================================
# EVIDENCE REFERENCES
# ==========================================

def render_evidence_references(
    evidence_ids: list[str],
) -> None:

    if evidence_ids:

        st.caption(

            "Supporting Evidence: "

            + " | ".join(evidence_ids)

        )


# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

def render_executive_summary(
    report: AnalyticalReport,
) -> None:

    st.subheader("📋 Executive Summary")

    with st.container(border=True):

        st.write(
            report.executive_summary
        )

        render_evidence_references(
            report.summary_evidence_ids
        )


# ==========================================
# ANALYTICAL FINDINGS
# ==========================================

def render_key_findings(
    report: AnalyticalReport,
) -> None:

    st.subheader("🔍 Key Analytical Findings")

    if not report.key_findings:

        st.info(
            "No analytical findings available."
        )

        return

    for index, finding in enumerate(
        report.key_findings,
        start=1,
    ):

        with st.container(border=True):

            st.markdown(
                f"**{index}. {finding.title}**"
            )

            st.caption(

                "Category: "

                + finding.category.replace(
                    "_", " "
                ).title()

            )

            st.markdown("**Observation**")

            st.write(
                finding.observation
            )

            st.markdown("**Interpretation**")

            st.write(
                finding.interpretation
            )

            render_evidence_references(
                finding.evidence_ids
            )


# ==========================================
# BUSINESS RECOMMENDATIONS
# ==========================================

def render_recommendations(
    report: AnalyticalReport,
) -> None:

    st.subheader("💡 Business Recommendations")

    if not report.recommendations:

        st.info(

            "The available evidence does not "

            "support specific recommendations."

        )

        return

    priority_order = {

        "high": 0,

        "medium": 1,

        "low": 2,

    }

    recommendations = sorted(

        report.recommendations,

        key=lambda item: priority_order.get(
            item.priority,
            3,
        ),

    )

    for index, recommendation in enumerate(
        recommendations,
        start=1,
    ):

        with st.container(border=True):

            st.markdown(

                f"**{index}. "

                f"{recommendation.title}**"

            )

            if recommendation.priority == "high":

                st.error("High Priority")

            elif recommendation.priority == "medium":

                st.warning("Medium Priority")

            else:

                st.info("Low Priority")

            st.markdown("**Recommended Action**")

            st.write(
                recommendation.recommendation
            )

            st.markdown("**Rationale**")

            st.write(
                recommendation.rationale
            )

            st.markdown("**Potential Impact**")

            st.write(
                recommendation.expected_impact
            )

            render_evidence_references(
                recommendation.evidence_ids
            )


# ==========================================
# ANALYTICAL LIMITATIONS
# ==========================================

def render_limitations(
    report: AnalyticalReport,
) -> None:

    st.subheader("⚠️ Analytical Limitations")

    if not report.limitations:

        st.info(

            "No specific limitations were "

            "reported by the AI."

        )

        return

    for limitation in report.limitations:

        with st.container(border=True):

            st.markdown(
                f"**{limitation.title}**"
            )

            st.write(
                limitation.description
            )

            st.markdown("**Potential Impact**")

            st.write(
                limitation.potential_impact
            )

            render_evidence_references(
                limitation.evidence_ids
            )


# ==========================================
# COMPLETE REPORT
# ==========================================

def render_analytical_report(
    report: AnalyticalReport,
) -> None:

    st.header(report.report_title)

    st.caption(

        f"Business Domain: "

        f"{report.business_domain}"

    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(

            "Analytical Findings",

            len(report.key_findings),

        )

    with col2:

        st.metric(

            "Recommendations",

            len(report.recommendations),

        )

    with col3:

        st.metric(

            "Identified Limitations",

            len(report.limitations),

        )

    st.divider()

    render_executive_summary(report)

    st.divider()

    render_key_findings(report)

    st.divider()

    render_recommendations(report)

    st.divider()

    render_limitations(report)

    st.divider()

    st.subheader("📝 Conclusion")

    with st.container(border=True):

        st.write(
            report.conclusion
        )

    st.caption(

        "AI-generated analysis based on calculated "

        "dataset evidence. Interpretations and "

        "recommendations should be reviewed "

        "before making business decisions."

    )

"""
AI Data Analyst Agent.

Main Streamlit application for intelligent
data cleaning, AI dashboard generation,
analytical insights and automated reporting.
"""

import hashlib
import re

from pathlib import Path
from contextlib import contextmanager
from html import escape

import pandas as pd
import streamlit as st

from src.etl.file_loader import load_data

from src.utils.profiler import (
    profile_dataset,
    get_missing_values,
)

from src.utils.datatype_detector import (
    detect_data_types,
)

from src.intelligence.column_intelligence import (
    analyze_columns,
)

from src.cleaning.recommendation_engine import (
    generate_cleaning_recommendations,
)

from src.cleaning.cleaner import clean_dataset

from src.dashboard.relationship_engine import (
    detect_relationships,
)

from src.intelligence.dataset_profiler import (
    build_dataset_profile,
)

from src.ai.agents.ai_orchestrator import (
    AIOrchestrator,
)

from src.dashboard.dashboard_renderer import (
    render_dashboard,
)

from src.reporting.evidence_builder import (
    build_analytical_evidence,
)

from src.reporting.report_generator import (
    ReportGenerator,
)

from src.reporting.report_renderer import (
    render_analytical_report,
)

from src.reporting.pdf_generator import (
    generate_pdf_report,
)

from src.ui.styles import apply_global_styles

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Data Analyst Agent",
    page_icon="🤖",
    layout="wide",
)

apply_global_styles()

# ==========================================
# MODERN AI LOADING COMPONENT
# ==========================================

@contextmanager
def ai_loading(
    title: str,
    description: str,
):

    placeholder = st.empty()

    html_content = f"""
<style>

.ai-loader-card {{
    background: linear-gradient(
        135deg,
        #0f172a,
        #1e1b4b,
        #172554
    );
    border: 1px solid rgba(129, 140, 248, 0.25);
    border-radius: 18px;
    padding: 36px 24px;
    margin: 16px 0;
    text-align: center;
    overflow: hidden;
}}

.ai-loader-orb {{
    width: 64px;
    height: 64px;
    margin: 0 auto 24px auto;
    border-radius: 50%;
    position: relative;

    background: conic-gradient(
        from 0deg,
        #6366f1,
        #a855f7,
        #22d3ee,
        #6366f1
    );

    box-shadow: 0 0 30px
        rgba(99, 102, 241, 0.45);

    animation: ai-rotate 1.8s linear infinite;
}}

.ai-loader-orb::after {{
    content: "";
    position: absolute;
    inset: 5px;
    border-radius: 50%;
    background: #151b36;
}}

.ai-loader-title {{
    color: #f8fafc;
    font-size: 22px;
    font-weight: 650;
    margin-bottom: 10px;
    letter-spacing: -0.4px;
}}

.ai-loader-description {{
    color: #a5b4fc;
    font-size: 14px;
    line-height: 1.6;
    max-width: 600px;
    margin: 0 auto 26px auto;
}}

.ai-progress-track {{
    width: 100%;
    max-width: 380px;
    height: 5px;
    margin: 0 auto;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    overflow: hidden;
}}

.ai-progress-bar {{
    width: 35%;
    height: 100%;
    border-radius: 20px;

    background: linear-gradient(
        90deg,
        #6366f1,
        #a855f7,
        #22d3ee
    );

    animation: ai-progress 1.8s ease-in-out infinite;
}}

.ai-loader-footer {{
    margin-top: 20px;
    color: #94a3b8;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 2px;
}}

.ai-loading-dot {{
    display: inline-block;
    width: 5px;
    height: 5px;
    margin: 0 2px;
    background: #818cf8;
    border-radius: 50%;

    animation: ai-dot 1.4s infinite ease-in-out;
}}

.ai-loading-dot:nth-child(2) {{
    animation-delay: 0.2s;
}}

.ai-loading-dot:nth-child(3) {{
    animation-delay: 0.4s;
}}

@keyframes ai-rotate {{
    from {{
        transform: rotate(0deg);
    }}
    to {{
        transform: rotate(360deg);
    }}
}}

@keyframes ai-progress {{
    0% {{
        transform: translateX(-100%);
    }}
    100% {{
        transform: translateX(300%);
    }}
}}

@keyframes ai-dot {{
    0%, 80%, 100% {{
        opacity: 0.3;
    }}
    40% {{
        opacity: 1;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    .ai-loader-orb,
    .ai-progress-bar,
    .ai-loading-dot {{
        animation: none;
    }}
}}

</style>

<div class="ai-loader-card" role="status" aria-live="polite">

    <div class="ai-loader-orb"></div>

    <div class="ai-loader-title">
        {escape(title)}
    </div>

    <div class="ai-loader-description">
        {escape(description)}
    </div>

    <div class="ai-progress-track">
        <div class="ai-progress-bar"></div>
    </div>

    <div class="ai-loader-footer">
        AI PROCESSING
        <span class="ai-loading-dot"></span>
        <span class="ai-loading-dot"></span>
        <span class="ai-loading-dot"></span>
    </div>

</div>
"""

    placeholder.html(html_content)

    try:

        yield

    finally:

        placeholder.empty()

# ==========================================
# AI RESOURCE MANAGEMENT
# ==========================================

@st.cache_resource
def get_ai_orchestrator():

    return AIOrchestrator()


@st.cache_resource
def get_report_generator():

    return ReportGenerator(
        max_attempts=3
    )


# ==========================================
# SESSION STATE
# ==========================================

SESSION_DEFAULTS = {

    "clean_df": None,

    "cleaning_summary": None,

    "cleaning_log": None,

    "is_cleaned": False,

    "last_uploaded_file": None,

    "dashboard_blueprint": None,

    "dashboard_metadata": None,

    "dashboard_relationships": None,

    "dashboard_profile": None,

    "analytical_report": None,

    "analytical_evidence": None,

    "report_signature": None,

    "report_pdf": None,

}


for key, default in SESSION_DEFAULTS.items():

    if key not in st.session_state:

        st.session_state[key] = default


# ==========================================
# RESET FUNCTIONS
# ==========================================

def reset_report_state():

    st.session_state.analytical_report = None

    st.session_state.analytical_evidence = None

    st.session_state.report_signature = None

    st.session_state.report_pdf = None


def reset_dashboard_state():

    st.session_state.dashboard_blueprint = None

    st.session_state.dashboard_metadata = None

    st.session_state.dashboard_relationships = None

    st.session_state.dashboard_profile = None

    reset_report_state()

    for key in list(st.session_state.keys()):

        if key.startswith("dashboard_filter_"):

            del st.session_state[key]


def reset_dataset_state():

    st.session_state.clean_df = None

    st.session_state.cleaning_summary = None

    st.session_state.cleaning_log = None

    st.session_state.is_cleaned = False

    reset_dashboard_state()


# ==========================================
# DYNAMIC REPORT FILE NAMING
# ==========================================

def generate_report_filename(
    dataset_filename: str,
    extension: str = "pdf",
) -> str:

    # Remove the dataset file extension.

    dataset_name = Path(
        dataset_filename
    ).stem

    # Replace spaces and unsupported characters.

    dataset_name = re.sub(
        r"[^\w-]+",
        "_",
        dataset_name,
    )

    # Remove unnecessary underscores.

    dataset_name = re.sub(
        r"_+",
        "_",
        dataset_name,
    ).strip("_")

    # Limit excessively long filenames.

    dataset_name = dataset_name[:100]

    if not dataset_name:

        dataset_name = "dataset"

    return (
        f"AI_{dataset_name}_report.{extension}"
    )

# ==========================================
# DATASET SIGNATURE
# ==========================================

def generate_report_signature(
    dataframe,
    blueprint,
):

    dataframe_hash = pd.util.hash_pandas_object(
        dataframe,
        index=True,
    ).values.tobytes()

    blueprint_hash = (
        blueprint.model_dump_json()
        .encode("utf-8")
    )

    return hashlib.sha256(
        dataframe_hash + blueprint_hash
    ).hexdigest()


# ==========================================
# DASHBOARD GENERATION PIPELINE
# ==========================================

def generate_dashboard_pipeline(clean_df):

    clean_metadata = analyze_columns(
        clean_df
    )

    relationships = detect_relationships(
        clean_df,
        clean_metadata,
    )

    dataset_profile = build_dataset_profile(
        dataframe=clean_df,
        metadata=clean_metadata,
        relationships=relationships,
    )

    orchestrator = get_ai_orchestrator()

    dashboard_blueprint = orchestrator.run(
        dataset_profile
    )

    return (
        clean_metadata,
        dashboard_blueprint,
        relationships,
        dataset_profile,
    )


# ==========================================
# AI REPORT GENERATION PIPELINE
# ==========================================

def generate_report_pipeline(
    dataframe,
    blueprint,
    dataset_profile,
):

    evidence = build_analytical_evidence(
        dataframe=dataframe,
        blueprint=blueprint,
        dataset_profile=dataset_profile,
    )

    generator = get_report_generator()

    report = generator.generate_from_evidence(
        evidence
    )

    return report, evidence


# ==========================================
# REPORT SECTION
# ==========================================

def render_report_section(
    filtered_df,
    blueprint,
    dataset_profile,
    dataset_filename,
):

    st.divider()

    st.header("🧠 AI Business Insights & Report")

    st.caption(
        "Generate an analytical report based on "
        "the currently displayed dashboard data."
    )

    if filtered_df is None or filtered_df.empty:

        reset_report_state()

        st.warning(
            "Select at least one matching record "
            "before generating an AI report."
        )

        return

    # ======================================
    # REPORT SIGNATURE
    # ======================================

    current_signature = generate_report_signature(
        filtered_df,
        blueprint,
    )

    report_exists = (
        st.session_state.analytical_report
        is not None
    )

    report_is_current = (
        report_exists
        and st.session_state.report_signature
        == current_signature
    )

    if report_exists and not report_is_current:

        reset_report_state()

        st.warning(
            "Dashboard filters have changed. "
            "Generate a new report to analyze "
            "the current selection."
        )

    st.info(
        f"Report scope: "
        f"{len(filtered_df):,} records and "
        f"{len(filtered_df.columns)} columns."
    )

    # ======================================
    # AI REPORT GENERATION
    # ======================================

    button_label = (
        "Regenerate AI Report"
        if report_is_current
        else "Generate AI Report"
    )

    if st.button(
        button_label,
        type="primary",
        use_container_width=True,
        key="generate_ai_report",
    ):

        try:

            with ai_loading(
                title="Generating Business Intelligence",
                description=(
                    "Analyzing performance, discovering growth "
                    "opportunities and preparing actionable "
                    "business recommendations."
                ),
            ):

                report, evidence = (
                    generate_report_pipeline(
                        dataframe=filtered_df,
                        blueprint=blueprint,
                        dataset_profile=dataset_profile,
                    )
                )

                st.session_state.analytical_report = (
                    report
                )

                st.session_state.analytical_evidence = (
                    evidence
                )

                st.session_state.report_signature = (
                    current_signature
                )

                # Invalidate previously generated PDF.

                st.session_state.report_pdf = None

            st.rerun()

        except Exception as error:

            st.error(
                f"Report generation failed: {error}"
            )

    # ======================================
    # DISPLAY GENERATED REPORT
    # ======================================

    if report_is_current:

        st.success(
            "AI analytical report generated successfully!"
        )

        # Use the same report for UI and PDF.

        report = st.session_state.analytical_report

        render_analytical_report(report)

        # ==================================
        # REPORT DOWNLOAD SECTION
        # ==================================

        st.divider()

        st.subheader("📥 Download Business Report")

        st.caption(
            "Export the same AI-generated insights, "
            "findings and recommendations displayed above."
        )

        # ==================================
        # LIGHTWEIGHT PDF GENERATION
        # ==================================

        if st.session_state.report_pdf is None:

            try:

                with st.spinner(
                    "Preparing your PDF report..."
                ):

                    st.session_state.report_pdf = (
                        generate_pdf_report(report)
                    )

            except Exception as error:

                st.error(
                    f"PDF generation failed: {error}"
                )

        # ==================================
        # DOWNLOAD OPTIONS
        # ==================================

        pdf_col, json_col = st.columns(2)

        with pdf_col:

            if st.session_state.report_pdf is not None:

                st.download_button(
                    label="📄 Download PDF Report",

                    data=st.session_state.report_pdf,

                    file_name=generate_report_filename(
                        dataset_filename,
                        extension="pdf",
                    ),

                    mime="application/pdf",

                    type="primary",

                    use_container_width=True,

                    key="download_pdf_report",

                    on_click="ignore",
                )

        with json_col:

            st.download_button(
                label="Download JSON Report",

                data=report.model_dump_json(
                    indent=2
                ),

                file_name=generate_report_filename(
                    dataset_filename,
                    extension="json",
                ),

                mime="application/json",

                use_container_width=True,

                key="download_json_report",

                on_click="ignore",
            )

        # ==================================
        # TECHNICAL EVIDENCE
        # ==================================

        with st.expander(
            "Supporting Analytical Evidence",
            expanded=False,
        ):

            st.json(
                st.session_state.analytical_evidence
            )

        with st.expander(
            "Structured AI Report",
            expanded=False,
        ):

            st.json(
                report.model_dump()
            )


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("🤖 AI Data Analyst Agent")

st.caption(
    "Intelligent Data Cleaning | "
    "AI Dashboards | "
    "Automated Business Insights"
)

st.caption("Version 1.0.0")


# ==========================================
# FILE UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "📂 Upload your dataset",
    type=["csv", "xlsx"],
)


if uploaded_file is None:

    if st.session_state.last_uploaded_file is not None:

        reset_dataset_state()

        st.session_state.last_uploaded_file = None

    st.info(
        "Upload a CSV or Excel dataset "
        "to begin your analysis."
    )

    st.stop()


# ==========================================
# FILE CHANGE DETECTION
# ==========================================

file_signature = hashlib.sha256(
    uploaded_file.getvalue()
).hexdigest()


if (
    st.session_state.last_uploaded_file
    != file_signature
):

    reset_dataset_state()

    st.session_state.last_uploaded_file = (
        file_signature
    )


# ==========================================
# DATASET LOADING
# ==========================================

try:

    df = load_data(uploaded_file)

except Exception as error:

    st.error(
        f"Unable to load dataset: {error}"
    )

    st.stop()


if df.empty:

    st.warning(
        "The uploaded dataset is empty."
    )

    st.stop()


profile = profile_dataset(df)

missing_df = get_missing_values(df)

missing_df = missing_df[
    missing_df["Missing Values"] > 0
]

datatype_df = detect_data_types(df)

column_metadata = analyze_columns(df)


column_intelligence_df = (

    pd.DataFrame.from_dict(
        column_metadata,
        orient="index",
    )

    .reset_index()

    .rename(
        columns={"index": "Column"}
    )

)


column_intelligence_df["sample_values"] = (

    column_intelligence_df["sample_values"]

    .apply(
        lambda values: ", ".join(
            map(str, values)
        )
    )

)


cleaning_recommendations = (
    generate_cleaning_recommendations(
        column_metadata
    )
)

cleaning_df = pd.DataFrame(
    cleaning_recommendations
)

st.success("Dataset loaded successfully!")


# ==========================================
# DATASET SUMMARY
# ==========================================

st.subheader("Dataset Summary")

col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Rows",
        f"{profile['rows']:,}",
    )


with col2:

    st.metric(
        "Columns",
        profile["columns"],
    )


with col3:

    st.metric(
        "Memory",
        f"{profile['memory_usage_mb']} MB",
    )


with col4:

    st.metric(
        "Missing Values",
        profile["missing_values"],
    )


with col5:

    st.metric(
        "Duplicate Rows",
        profile["duplicate_rows"],
    )


# ==========================================
# DATA QUALITY REPORT
# ==========================================

st.subheader("Data Quality Report")

if missing_df.empty:

    st.success(
        "No missing values detected."
    )

else:

    st.dataframe(
        missing_df,
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# DATA TYPE REPORT
# ==========================================

st.subheader("Data Type Report")

st.dataframe(
    datatype_df,
    use_container_width=True,
    hide_index=True,
)


# ==========================================
# COLUMN INTELLIGENCE
# ==========================================

st.subheader("Column Intelligence")

st.dataframe(

    column_intelligence_df[

        [
            "Column",
            "semantic_type",
            "missing_values",
            "unique_values",
            "sample_values",
        ]

    ],

    use_container_width=True,

    hide_index=True,

)


# ==========================================
# CLEANING RECOMMENDATIONS
# ==========================================

st.subheader("Cleaning Recommendations")

if cleaning_df.empty:

    st.success(
        "No cleaning recommendations found."
    )

else:

    st.dataframe(
        cleaning_df,
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# INTELLIGENT DATA CLEANING
# ==========================================

if not st.session_state.is_cleaned:

    st.divider()

    if st.button(
        "Clean Dataset",
        type="primary",
        use_container_width=True,
    ):

        try:

            with ai_loading(
                title="Preparing Your Dataset",
                description=(
                    "Identifying missing values, resolving "
                    "duplicates and improving data quality."
                ),
            ):
                (
                    clean_df,
                    clean_summary,
                    cleaning_log,
                ) = clean_dataset(
                    df,
                    column_metadata,
                )

                st.session_state.clean_df = (
                    clean_df
                )

                st.session_state.cleaning_summary = (
                    clean_summary
                )

                st.session_state.cleaning_log = (
                    cleaning_log
                )

                st.session_state.is_cleaned = True

                reset_dashboard_state()

            st.rerun()

        except Exception as error:

            st.error(
                f"Dataset cleaning failed: {error}"
            )


# ==========================================
# CLEANING RESULTS
# ==========================================

if st.session_state.is_cleaned:

    st.success(
        "Dataset cleaned successfully!"
    )

    st.subheader("Cleaning Results")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(

            "Missing Values Filled",

            st.session_state.cleaning_summary[
                "missing_values_filled"
            ],

        )

    with col2:

        st.metric(

            "Duplicate Rows Removed",

            st.session_state.cleaning_summary[
                "duplicate_rows_removed"
            ],

        )

    with col3:

        st.metric(

            "Text Columns Trimmed",

            st.session_state.cleaning_summary[
                "text_columns_trimmed"
            ],

        )

    tab1, tab2, tab3 = st.tabs(

        [
            "Original Dataset",
            "Cleaned Dataset",
            "Cleaning Summary",
        ]

    )

    with tab1:

        st.dataframe(
            df.head(20),
            use_container_width=True,
            hide_index=True,
        )

    with tab2:

        st.dataframe(
            st.session_state.clean_df.head(20),
            use_container_width=True,
            hide_index=True,
        )

    with tab3:

        summary_df = pd.DataFrame({

            "Cleaning Action": list(
                st.session_state.cleaning_summary.keys()
            ),

            "Count": list(
                st.session_state.cleaning_summary.values()
            ),

        })

        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True,
        )

    # =====================================
    # AI DASHBOARD
    # =====================================

    st.divider()

    st.header("🤖 AI Dashboard")

    if st.session_state.clean_df.empty:

        st.warning(
            "No records remain after data cleaning."
        )

        st.stop()

    # =====================================
    # DASHBOARD GENERATION
    # =====================================

    if st.session_state.dashboard_blueprint is None:

        if st.button(
            "Generate AI Dashboard",
            type="primary",
            use_container_width=True,
        ):

            try:

                with ai_loading(
                    title="Designing Your AI Dashboard",
                    description=(
                        "Understanding your dataset, identifying "
                        "key metrics and creating intelligent "
                        "visualizations."
                    ),
                ):

                    (
                        clean_metadata,
                        dashboard_blueprint,
                        relationships,
                        dataset_profile,
                    ) = generate_dashboard_pipeline(
                        st.session_state.clean_df
                    )

                    st.session_state.dashboard_blueprint = (
                        dashboard_blueprint
                    )

                    st.session_state.dashboard_metadata = (
                        clean_metadata
                    )

                    st.session_state.dashboard_relationships = (
                        relationships
                    )

                    st.session_state.dashboard_profile = (
                        dataset_profile
                    )

                    reset_report_state()

                st.rerun()

            except Exception as error:

                st.error(
                    f"Dashboard generation failed: {error}"
                )

    # =====================================
    # DISPLAY AI DASHBOARD
    # =====================================

    else:

        dashboard_blueprint = (
            st.session_state.dashboard_blueprint
        )

        st.success(
            "AI dashboard generated successfully!"
        )

        if st.button(
            "Regenerate AI Dashboard"
        ):

            reset_dashboard_state()

            st.rerun()

        with st.expander(
            "AI-Generated Dashboard Blueprint",
            expanded=False,
        ):

            st.json(
                dashboard_blueprint.model_dump()
            )

        # =================================
        # RENDER FILTERED DASHBOARD
        # =================================

        filtered_df = render_dashboard(
            st.session_state.clean_df,
            dashboard_blueprint,
        )

        # =================================
        # AI REPORT INTEGRATION
        # =================================

        render_report_section(
            filtered_df=filtered_df,

            blueprint=dashboard_blueprint,

            dataset_profile=(
                st.session_state.dashboard_profile
            ),

            dataset_filename=uploaded_file.name,
        )

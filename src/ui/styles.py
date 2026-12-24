"""
Global UI Design System.

Provides consistent application styling
and reusable visual components.

Contains no analytical or AI logic.
"""

from __future__ import annotations

from html import escape

import streamlit as st


# ==========================================
# DESIGN TOKENS
# ==========================================

COLORS = {
    "background": "#0B1120",
    "sidebar": "#0F172A",
    "surface": "#111C30",
    "primary": "#6366F1",
    "secondary": "#A855F7",
    "cyan": "#22D3EE",
    "success": "#10B981",
    "warning": "#F59E0B",
    "error": "#F43F5E",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "border": "#243247",
}


CHART_COLORS = [
    "#818CF8",
    "#22D3EE",
    "#A78BFA",
    "#34D399",
    "#FBBF24",
    "#F472B6",
    "#60A5FA",
    "#FB923C",
    "#2DD4BF",
    "#C084FC",
]


# ==========================================
# GLOBAL APPLICATION STYLING
# ==========================================

def apply_global_styles() -> None:

    st.html("""
<style>

/* ========================================
   APPLICATION LAYOUT
======================================== */

.stApp {
    background: #0B1120;
    color: #F8FAFC;
}

.block-container {
    max-width: 1600px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
}


/* ========================================
   TYPOGRAPHY
======================================== */

h1, h2, h3, h4 {
    letter-spacing: -0.6px;
}

h1 {
    font-weight: 750;
}

h2, h3 {
    font-weight: 650;
}

[data-testid="stCaptionContainer"] {
    color: #94A3B8;
}


/* ========================================
   SIDEBAR
======================================== */

[data-testid="stSidebar"] {
    background: #0F172A;
    border-right: 1px solid #243247;
}


/* ========================================
   BUTTONS
======================================== */

.stButton > button,
.stDownloadButton > button {

    border-radius: 10px;
    min-height: 44px;
    font-weight: 600;

    transition:
        background 0.2s ease,
        border-color 0.2s ease,
        box-shadow 0.2s ease;
}

button[kind="primary"] {

    background: linear-gradient(
        135deg,
        #4F46E5,
        #6366F1
    );

    color: #FFFFFF;
    border: 1px solid #6366F1;
}

button[kind="primary"]:hover {

    background: linear-gradient(
        135deg,
        #6366F1,
        #7C3AED
    );

    box-shadow: 0 4px 18px
        rgba(99, 102, 241, 0.25);
}


/* ========================================
   METRIC CARDS
======================================== */

[data-testid="stMetric"] {

    background: #111C30;
    border: 1px solid #243247;
    border-radius: 14px;
    padding: 20px;
    min-height: 115px;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

[data-testid="stMetricValue"] {
    color: #F8FAFC;
    font-weight: 700;
    letter-spacing: -0.8px;
}


/* ========================================
   BORDERED CONTAINERS
======================================== */

[data-testid="stVerticalBlockBorderWrapper"] {

    border-color: #243247;
    border-radius: 14px;
}


/* ========================================
   FILE UPLOADER
======================================== */

[data-testid="stFileUploaderDropzone"] {

    background: #111C30;
    border: 1px dashed #475569;
    border-radius: 14px;
    padding: 24px;
}


/* ========================================
   EXPANDERS
======================================== */

[data-testid="stExpander"] {

    background: #0F172A;
    border-radius: 12px;
}


/* ========================================
   DATA TABLES
======================================== */

[data-testid="stDataFrame"] {

    border-radius: 10px;
    overflow: hidden;
}


/* ========================================
   DIVIDERS
======================================== */

hr {
    border-color: #243247;
}


/* ========================================
   TABS
======================================== */

.stTabs [data-baseweb="tab-list"] {

    gap: 8px;
}

.stTabs [data-baseweb="tab"] {

    border-radius: 8px 8px 0 0;
    padding: 12px 18px;
    font-weight: 600;
}


/* ========================================
   APPLICATION HERO
======================================== */

.app-hero {

    background: linear-gradient(
        120deg,
        #111C30,
        #171A3D,
        #172554
    );

    border: 1px solid #303B60;
    border-radius: 20px;
    padding: 36px;
    margin-bottom: 28px;
}

.app-hero-badge {

    display: inline-block;
    background: rgba(99, 102, 241, 0.15);
    border: 1px solid rgba(129, 140, 248, 0.25);
    color: #A5B4FC;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
}

.app-hero-title {

    color: #F8FAFC;
    font-size: clamp(28px, 4vw, 42px);
    font-weight: 750;
    letter-spacing: -1.5px;
    margin: 16px 0 10px;
    line-height: 1.2;
}

.app-hero-description {

    color: #CBD5E1;
    font-size: 15px;
    line-height: 1.7;
    max-width: 800px;
}


/* ========================================
   SECTION HEADINGS
======================================== */

.section-heading {

    margin-top: 24px;
    margin-bottom: 18px;
}

.section-eyebrow {

    color: #818CF8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.8px;
    text-transform: uppercase;
}

.section-title {

    color: #F8FAFC;
    font-size: 25px;
    font-weight: 700;
    letter-spacing: -0.6px;
    margin: 5px 0;
}

.section-description {

    color: #94A3B8;
    font-size: 14px;
    line-height: 1.6;
}


/* ========================================
   PRIORITY BADGES
======================================== */

.priority-badge {

    display: inline-block;
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin: 6px 0 12px;
}

.priority-high {

    background: rgba(244, 63, 94, 0.12);
    color: #FDA4AF;
    border: 1px solid rgba(244, 63, 94, 0.25);
}

.priority-medium {

    background: rgba(245, 158, 11, 0.12);
    color: #FCD34D;
    border: 1px solid rgba(245, 158, 11, 0.25);
}

.priority-low {

    background: rgba(16, 185, 129, 0.12);
    color: #6EE7B7;
    border: 1px solid rgba(16, 185, 129, 0.25);
}


/* ========================================
   RESPONSIVE LAYOUT
======================================== */

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 2rem;
    }

    .app-hero {
        padding: 24px;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }
}

</style>
""")


# ==========================================
# APPLICATION HERO COMPONENT
# ==========================================

def render_hero(
    title: str,
    description: str,
    badge: str = "AI-POWERED ANALYTICS",
) -> None:

    st.html(f"""
<div class="app-hero">

    <div class="app-hero-badge">
        {escape(badge)}
    </div>

    <div class="app-hero-title">
        {escape(title)}
    </div>

    <div class="app-hero-description">
        {escape(description)}
    </div>

</div>
""")


# ==========================================
# SECTION HEADING COMPONENT
# ==========================================

def render_section_heading(
    title: str,
    description: str = "",
    eyebrow: str = "",
) -> None:

    st.html(f"""
<div class="section-heading">

    <div class="section-eyebrow">
        {escape(eyebrow)}
    </div>

    <div class="section-title">
        {escape(title)}
    </div>

    <div class="section-description">
        {escape(description)}
    </div>

</div>
""")


# ==========================================
# PRIORITY BADGE COMPONENT
# ==========================================

def render_priority_badge(
    priority: str,
) -> None:

    priority = priority.strip().lower()

    if priority not in {
        "high",
        "medium",
        "low",
    }:
        priority = "low"

    st.html(f"""
<span class="priority-badge priority-{priority}">
    {escape(priority.upper())} PRIORITY
</span>
""")

"""
Modern AI Analytical PDF Report Generator.

Generates lightweight, visually appealing PDF reports
using already generated AI analytical reports.
"""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

from src.reporting.insight_models import (
    AnalyticalReport,
)


# ==========================================
# DESIGN THEME
# ==========================================

NAVY = colors.HexColor("#0F172A")
INDIGO = colors.HexColor("#6366F1")
TEAL = colors.HexColor("#0D9488")

TEXT = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")

BACKGROUND = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#E2E8F0")

WHITE = colors.white

PRIORITY_COLORS = {
    "high": colors.HexColor("#B91C1C"),
    "medium": colors.HexColor("#B45309"),
    "low": colors.HexColor("#047857"),
}


# ==========================================
# TYPOGRAPHY
# ==========================================

STYLES = {

    "title": ParagraphStyle(
        name="ReportTitle",
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=29,
        textColor=WHITE,
    ),

    "subtitle": ParagraphStyle(
        name="Subtitle",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#CBD5E1"),
    ),

    "section": ParagraphStyle(
        name="Section",
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        textColor=NAVY,
        spaceBefore=16,
        spaceAfter=10,
        keepWithNext=True,
    ),

    "heading": ParagraphStyle(
        name="CardHeading",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=NAVY,
        spaceAfter=6,
    ),

    "body": ParagraphStyle(
        name="Body",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=TEXT,
        spaceAfter=5,
    ),

    "caption": ParagraphStyle(
        name="Caption",
        fontName="Helvetica",
        fontSize=8,
        leading=12,
        textColor=MUTED,
    ),

    "metric": ParagraphStyle(
        name="Metric",
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=30,
        textColor=INDIGO,
        alignment=TA_CENTER,
    ),

    "metric_label": ParagraphStyle(
        name="MetricLabel",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=MUTED,
        alignment=TA_CENTER,
    ),

}


# ==========================================
# SAFE TEXT FORMATTING
# ==========================================

def safe_text(value) -> str:

    if value is None:
        return ""

    return escape(str(value)).replace(
        "\n", "<br/>"
    )


def paragraph(
    text,
    style="body",
):

    return Paragraph(
        safe_text(text),
        STYLES[style],
    )


def labelled_paragraph(
    label,
    value,
):

    return Paragraph(
        f"<b>{safe_text(label)}:</b> "
        f"{safe_text(value)}",
        STYLES["body"],
    )


# ==========================================
# MODERN REPORT CARD
# ==========================================

def create_card(
    content,
    width,
    accent=INDIGO,
):

    card = Table(
        [[content]],
        colWidths=[width],
    )

    card.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, -1),
                BACKGROUND,
            ),

            (
                "BOX",
                (0, 0),
                (-1, -1),
                0.5,
                BORDER,
            ),

            (
                "LINEBEFORE",
                (0, 0),
                (0, -1),
                3,
                accent,
            ),

            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),

        ])

    )

    return card


# ==========================================
# SECTION HEADINGS
# ==========================================

def add_section(
    story,
    title,
    anchor,
):

    story.append(

        Paragraph(

            f'<a name="{anchor}"/>'
            f'{safe_text(title)}',

            STYLES["section"],

        )

    )


# ==========================================
# PAGE HEADER AND FOOTER
# ==========================================

def decorate_page(
    canvas,
    document,
):

    canvas.saveState()

    page_width, page_height = A4

    # Top accent strip

    canvas.setFillColor(INDIGO)

    canvas.rect(
        0,
        page_height - 5,
        page_width,
        5,
        fill=1,
        stroke=0,
    )

    # Footer separator

    canvas.setStrokeColor(BORDER)

    canvas.line(
        36,
        40,
        page_width - 36,
        40,
    )

    canvas.setFont(
        "Helvetica",
        8,
    )

    canvas.setFillColor(MUTED)

    canvas.drawString(
        36,
        25,
        "AI Data Analyst Agent | Business Intelligence",
    )

    canvas.drawRightString(
        page_width - 36,
        25,
        f"Page {document.page}",
    )

    canvas.restoreState()


# ==========================================
# COMPLETE PDF GENERATION
# ==========================================

def generate_pdf_report(
    report: AnalyticalReport,
) -> bytes:

    """
    Generate PDF bytes entirely in memory.

    No AI requests, dataset calculations,
    temporary files or external rendering.
    """

    buffer = BytesIO()

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=36,
        leftMargin=36,
        topMargin=32,
        bottomMargin=55,

        title=report.report_title,

        author="AI Data Analyst Agent",

        pageCompression=1,

    )

    width = document.width - 12

    story = []

    # ======================================
    # REPORT HEADER
    # ======================================

    header_content = [

        paragraph(
            "AI BUSINESS INTELLIGENCE",
            "subtitle",
        ),

        Spacer(1, 8),

        paragraph(
            report.report_title,
            "title",
        ),

        Spacer(1, 8),

        paragraph(
            f"Business Domain: {report.business_domain}",
            "subtitle",
        ),

        paragraph(
            f"Generated: {datetime.now():%d %B %Y}",
            "subtitle",
        ),

    ]

    header = Table(
        [[header_content]],
        colWidths=[width],
    )

    header.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (-1, -1), NAVY),

            ("LEFTPADDING", (0, 0), (-1, -1), 20),
            ("RIGHTPADDING", (0, 0), (-1, -1), 20),
            ("TOPPADDING", (0, 0), (-1, -1), 20),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 20),

        ])

    )

    story.append(header)

    story.append(Spacer(1, 16))

    # ======================================
    # REPORT OVERVIEW
    # ======================================

    metrics = [

        (
            len(report.key_findings),
            "Key Findings",
        ),

        (
            len(report.recommendations),
            "Recommendations",
        ),

        (
            len(report.limitations),
            "Limitations",
        ),

    ]

    metric_cells = []

    for value, label in metrics:

        metric_cells.append([

            paragraph(value, "metric"),

            paragraph(label, "metric_label"),

        ])

    metric_table = Table(

        [metric_cells],

        colWidths=[width / 3] * 3,

    )

    metric_table.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (-1, -1), BACKGROUND),

            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),

            ("TOPPADDING", (0, 0), (-1, -1), 12),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ])

    )

    story.append(metric_table)

    story.append(Spacer(1, 12))

    # ======================================
    # CLICKABLE NAVIGATION
    # ======================================

    navigation = Paragraph(

        '<link href="#summary" color="#4F46E5">'
        'Summary</link> | '

        '<link href="#findings" color="#4F46E5">'
        'Findings</link> | '

        '<link href="#recommendations" color="#4F46E5">'
        'Recommendations</link> | '

        '<link href="#limitations" color="#4F46E5">'
        'Limitations</link> | '

        '<link href="#conclusion" color="#4F46E5">'
        'Conclusion</link>',

        STYLES["caption"],

    )

    story.append(navigation)

    # ======================================
    # EXECUTIVE SUMMARY
    # ======================================

    add_section(
        story,
        "Executive Summary",
        "summary",
    )

    story.append(

        create_card(

            [
                paragraph(
                    report.executive_summary
                )
            ],

            width,

            accent=TEAL,

        )

    )

    # ======================================
    # KEY ANALYTICAL FINDINGS
    # ======================================

    add_section(
        story,
        "Key Analytical Findings",
        "findings",
    )

    if not report.key_findings:

        story.append(
            paragraph("No findings available.")
        )

    for index, finding in enumerate(
        report.key_findings,
        start=1,
    ):

        content = [

            paragraph(
                f"{index}. {finding.title}",
                "heading",
            ),

            labelled_paragraph(
                "Observation",
                finding.observation,
            ),

            labelled_paragraph(
                "Interpretation",
                finding.interpretation,
            ),

            paragraph(
                "Evidence: "
                + " | ".join(finding.evidence_ids),
                "caption",
            ),

        ]

        story.append(

            KeepTogether([

                create_card(content, width),

                Spacer(1, 9),

            ])

        )

    # ======================================
    # BUSINESS RECOMMENDATIONS
    # ======================================

    add_section(
        story,
        "Business Recommendations",
        "recommendations",
    )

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

    if not recommendations:

        story.append(
            paragraph(
                "No specific recommendations available."
            )
        )

    for index, recommendation in enumerate(
        recommendations,
        start=1,
    ):

        priority_color = PRIORITY_COLORS.get(
            recommendation.priority,
            INDIGO,
        )

        priority_style = ParagraphStyle(

            name=f"Priority{index}",

            fontName="Helvetica-Bold",

            fontSize=9,

            leading=13,

            textColor=priority_color,

            spaceAfter=6,

        )

        content = [

            paragraph(
                f"{index}. {recommendation.title}",
                "heading",
            ),

            Paragraph(

                safe_text(
                    recommendation.priority.upper()
                    + " PRIORITY"
                ),

                priority_style,

            ),

            labelled_paragraph(
                "Recommended Action",
                recommendation.recommendation,
            ),

            labelled_paragraph(
                "Business Rationale",
                recommendation.rationale,
            ),

            labelled_paragraph(
                "Potential Impact",
                recommendation.expected_impact,
            ),

            paragraph(

                "Evidence: "

                + " | ".join(
                    recommendation.evidence_ids
                ),

                "caption",

            ),

        ]

        story.append(

            KeepTogether([

                create_card(
                    content,
                    width,
                    accent=priority_color,
                ),

                Spacer(1, 9),

            ])

        )

    # ======================================
    # ANALYTICAL LIMITATIONS
    # ======================================

    add_section(
        story,
        "Analytical Limitations",
        "limitations",
    )

    if not report.limitations:

        story.append(

            paragraph(
                "No specific limitations were reported."
            )

        )

    for limitation in report.limitations:

        content = [

            paragraph(
                limitation.title,
                "heading",
            ),

            paragraph(
                limitation.description
            ),

            labelled_paragraph(
                "Potential Impact",
                limitation.potential_impact,
            ),

        ]

        story.append(

            KeepTogether([

                create_card(
                    content,
                    width,
                    accent=PRIORITY_COLORS["medium"],
                ),

                Spacer(1, 9),

            ])

        )

    # ======================================
    # CONCLUSION
    # ======================================

    add_section(
        story,
        "Conclusion",
        "conclusion",
    )

    story.append(

        create_card(

            [
                paragraph(report.conclusion)
            ],

            width,

            accent=TEAL,

        )

    )

    story.append(Spacer(1, 14))

    story.append(

        paragraph(

            "This report contains AI-generated analysis "
            "based on calculated dataset evidence. "
            "Recommendations and potential financial "
            "impacts should be reviewed before making "
            "business decisions.",

            "caption",

        )

    )

    # ======================================
    # BUILD PDF
    # ======================================

    document.build(

        story,

        onFirstPage=decorate_page,

        onLaterPages=decorate_page,

    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes

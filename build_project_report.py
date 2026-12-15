from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "reports" / "IT_Helpdesk_Project_Report.pdf"
CHARTS = ROOT / "reports" / "charts"


NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#2B6CB0")
LIGHT_BLUE = colors.HexColor("#DCEAF7")
LIGHT_GRAY = colors.HexColor("#F4F6F9")
BORDER = colors.HexColor("#D9E2EC")
RED = colors.HexColor("#D9534F")


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="CoverTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=17,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
    )
)
styles.add(
    ParagraphStyle(
        name="Section",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=NAVY,
        spaceBefore=4,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeader",
        parent=styles["Body"],
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="TableCell",
        parent=styles["Body"],
        fontSize=8,
        leading=10,
    )
)


def table(data, widths=None, header=True):
    formatted_data = []
    for row_index, row in enumerate(data):
        formatted_row = []
        for cell in row:
            if isinstance(cell, Paragraph):
                formatted_row.append(cell)
            else:
                style = styles["TableHeader"] if header and row_index == 0 else styles["TableCell"]
                formatted_row.append(Paragraph(escape(str(cell)), style))
        formatted_data.append(formatted_row)

    result = Table(formatted_data, colWidths=widths, repeatRows=1 if header else 0)
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("LEADING", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return result


def kpi_card(label, value, alert=False):
    card = Table(
        [[Paragraph(f"<b>{value}</b>", styles["Normal"])],
         [Paragraph(label, styles["Body"])]],
        colWidths=[55 * mm],
        rowHeights=[18 * mm, 9 * mm],
    )
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("TEXTCOLOR", (0, 0), (-1, 0), RED if alert else NAVY),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
                ("LINEBEFORE", (0, 0), (0, -1), 4, RED if alert else BLUE),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return card


def page_header(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(15 * mm, A4[1] - 8 * mm, "IT HELPDESK ANALYTICS")
    canvas.setStrokeColor(BORDER)
    canvas.line(15 * mm, 12 * mm, A4[0] - 15 * mm, 12 * mm)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(A4[0] - 15 * mm, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


story = []

# Cover
story += [
    Spacer(1, 25 * mm),
    Paragraph("IT HELPDESK ANALYTICS", styles["CoverTitle"]),
    Paragraph(
        "IT Help-Desk Ticket Analysis and SLA Dashboard",
        styles["CoverSubtitle"],
    ),
    Spacer(1, 12 * mm),
]

cover_table = table(
    [
        ["Project detail", "Description"],
        ["Student", "Akash Yadav"],
        ["Roll No.", "2500320100126"],
        ["Programme", "B.Tech CSE, 2nd Year (Data Analytics)"],
        ["Course", "Data Analyst"],
        ["Project role", "Data Analyst"],
        ["Domain", "Operations, IT and Supply Chain"],
        ["Dataset", "Synthetic IT help-desk ticket export"],
        ["Analysis period", "June 2026 - November 2026"],
        [
            "Tools",
            "Python, Pandas, NumPy, Matplotlib, Seaborn, Oracle SQL, Power BI, Streamlit",
        ],
        ["Clean dataset", "990 validated tickets"],
        ["Report date", "15 December 2026"],
        [
            "GitHub",
            Paragraph(
                '<link href="https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/tree/main">'
                "Akashyadav-96/IT_Helpdesk_Ticket_Analysis</link>",
                styles["Body"],
            ),
        ],
        [
            "Live demo",
            Paragraph(
                '<link href="https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/">'
                "https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/</link>",
                styles["Body"],
            ),
        ],
        [
            "GitHub Pages walkthrough",
            Paragraph(
                '<link href="https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/blob/main/reports/helpdesk_dashboard_demo.webm">'
                "Watch the same GitHub Pages dashboard (20.1-second video)</link>",
                styles["Body"],
            ),
        ],
    ],
    widths=[42 * mm, 111 * mm],
)
story += [
    cover_table,
    Spacer(1, 10 * mm),
    Paragraph(
        "<b>Scope note:</b> This report describes a synthetic dataset. "
        "Findings are descriptive and should not be interpreted as live "
        "enterprise performance or predictive forecasts.",
        styles["Body"],
    ),
    PageBreak(),
]

# KPI cards
story.append(Paragraph("Executive summary", styles["Section"]))
cards = Table(
    [
        [
            kpi_card("Clean tickets", "990"),
            kpi_card("Resolved / closed", "825"),
            kpi_card("Open / in progress", "165"),
        ],
        [
            kpi_card("Avg. resolution", "8.86h"),
            kpi_card("SLA breach rate", "23.03%", alert=True),
            kpi_card("Reopened tickets", "88"),
        ],
    ],
    colWidths=[57 * mm, 57 * mm, 57 * mm],
    rowHeights=[30 * mm, 30 * mm],
)
cards.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 1),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                           ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
story += [cards, Spacer(1, 8 * mm)]

story.append(
    table(
        [
            ["Finding", "Observed value"],
            ["Top category", "Software - 230 tickets"],
            ["Top department", "Operations - 215 tickets"],
            ["Largest priority", "Medium - 409 tickets"],
            ["Highest breach priority", "Critical - 34.33%"],
            ["Weekend-created tickets", "267 - 26.97%"],
        ],
        widths=[75 * mm, 78 * mm],
    )
)
story.append(PageBreak())

# Priority and category charts
story.append(Paragraph("Portfolio overview", styles["Section"]))
for chart_name, title in [
    ("01_tickets_by_priority.png", "Tickets by priority"),
    ("02_tickets_by_category.png", "Tickets by category"),
]:
    chart_path = CHARTS / chart_name
    if chart_path.exists():
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Image(str(chart_path), width=155 * mm, height=82 * mm))
        story.append(Spacer(1, 4 * mm))
story.append(PageBreak())

# SLA and operations
story.append(Paragraph("SLA and operational analysis", styles["Section"]))
for chart_name, title in [
    ("04_sla_met_vs_breached.png", "SLA met versus breached"),
    ("06_avg_resolution_by_priority.png", "Average resolution time by priority"),
    ("05_department_tickets.png", "Department-wise tickets"),
]:
    chart_path = CHARTS / chart_name
    if chart_path.exists():
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Image(str(chart_path), width=155 * mm, height=82 * mm))
        story.append(Spacer(1, 4 * mm))
story.append(PageBreak())

# Results tables
story.append(Paragraph("SLA performance by priority", styles["Section"]))
story.append(
    table(
        [
            ["Priority", "SLA target", "Resolved", "Breached", "Breach rate", "Avg. hours"],
            ["Critical", "2 hours", "67", "23", "34.33%", "2.09"],
            ["High", "4 hours", "210", "57", "27.14%", "3.66"],
            ["Medium", "8 hours", "333", "75", "22.52%", "6.94"],
            ["Low", "24 hours", "215", "35", "16.28%", "19.04"],
        ],
        widths=[27 * mm, 25 * mm, 25 * mm, 25 * mm, 29 * mm, 25 * mm],
    )
)
story += [Spacer(1, 8 * mm), Paragraph("Data quality", styles["Section"])]
story.append(
    table(
        [
            ["Check", "Result"],
            ["Raw records", "1,015"],
            ["Duplicate Ticket_ID rows removed", "15"],
            ["Invalid records excluded", "10"],
            ["Clean records", "990"],
            ["Missing Department values", "6; retained as Unknown"],
            ["Missing Assigned_Agent values", "5; retained as Unassigned"],
            ["Closed tickets missing Closed_Date", "10; retained as null"],
        ],
        widths=[82 * mm, 71 * mm],
    )
)
story.append(PageBreak())

# Interpretation and recommendations
story.append(Paragraph("Insights and recommendations", styles["Section"]))
insights = [
    "Critical tickets have the highest SLA breach rate at 34.33%.",
    "Low-priority tickets have the longest average resolution time at 19.04 hours.",
    "Software is the leading category and may benefit from stronger self-service support.",
    "A reopen rate of 8.89% indicates a need for closure verification.",
    "Weekend demand represents 26.97% of all tickets.",
]
for insight in insights:
    story.append(Paragraph(f"• {insight}", styles["Body"]))
    story.append(Spacer(1, 3 * mm))

story += [Spacer(1, 5 * mm), Paragraph("Recommended actions", styles["Heading2"])]
recommendations = [
    "Add rapid escalation alerts for Critical and High tickets.",
    "Expand knowledge articles and automated checks for Software issues.",
    "Review weekend staffing and on-call coverage.",
    "Add a closure-verification checklist to reduce reopen rates.",
    "Validate required fields and timestamp ordering before export.",
]
for index, recommendation in enumerate(recommendations, 1):
    story.append(Paragraph(f"{index}. {recommendation}", styles["Body"]))
    story.append(Spacer(1, 2 * mm))

story += [Spacer(1, 8 * mm), Paragraph("Limitations and future work", styles["Section"])]
limitations = [
    "The dataset is synthetic rather than verified enterprise ticket data.",
    "SLA is measured in calendar hours rather than business hours.",
    "The analysis is descriptive and does not provide predictive risk scores.",
    "Future work should integrate live ITSM exports, business-hour calendars and scheduled refreshes.",
]
for limitation in limitations:
    story.append(Paragraph(f"• {limitation}", styles["Body"]))
    story.append(Spacer(1, 3 * mm))

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=18 * mm,
    rightMargin=18 * mm,
    topMargin=18 * mm,
    bottomMargin=16 * mm,
    title="IT Help-Desk Ticket Analysis and SLA Dashboard",
    author="IT Helpdesk Ticket Analysis Project",
)
doc.build(story, onFirstPage=page_header, onLaterPages=page_header)
print(OUTPUT)

import re
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Image, Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "IT_Helpdesk_Project_Report.pdf"
RAW_CSV = ROOT / "data" / "raw" / "helpdesk_tickets.csv"
CLEAN_CSV = ROOT / "data" / "processed" / "helpdesk_cleaned.csv"
QUALITY_CSV = REPORTS / "data_quality_report.csv"
CHARTS = REPORTS / "charts"

PAGE_W, PAGE_H = A4
MARGIN = 42
CONTENT_W = PAGE_W - 2 * MARGIN
TOTAL_PAGES = 16
BOTTOM_LIMIT = 48
GITHUB_ROOT = "https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis"
GITHUB_PAGES = "https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/"

NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#2B6CB0")
PALE_BLUE = colors.HexColor("#EAF2F9")
LIGHT = colors.HexColor("#F4F6F9")
BORDER = colors.HexColor("#D7E0EA")
INK = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#64748B")
RED = colors.HexColor("#B54745")
GREEN = colors.HexColor("#23745B")

BODY = ParagraphStyle(
    "Body",
    fontName="Helvetica",
    fontSize=8.4,
    leading=11.5,
    textColor=INK,
    alignment=TA_LEFT,
    spaceAfter=2,
)
BODY_SMALL = ParagraphStyle(
    "BodySmall",
    parent=BODY,
    fontSize=7.4,
    leading=9.4,
)
TABLE_CELL = ParagraphStyle(
    "TableCell",
    parent=BODY,
    fontSize=7.2,
    leading=9,
)
TABLE_SMALL = ParagraphStyle(
    "TableSmall",
    parent=TABLE_CELL,
    fontSize=6.4,
    leading=7.8,
)
TABLE_HEADER = ParagraphStyle(
    "TableHeader",
    parent=TABLE_CELL,
    fontName="Helvetica-Bold",
    textColor=colors.white,
)
TABLE_HEADER_SMALL = ParagraphStyle(
    "TableHeaderSmall",
    parent=TABLE_SMALL,
    fontName="Helvetica-Bold",
    textColor=colors.white,
)
SECTION_TITLE = ParagraphStyle(
    "SectionTitle",
    fontName="Helvetica-Bold",
    fontSize=17,
    leading=20,
    textColor=NAVY,
    spaceAfter=7,
)
SUBHEADING = ParagraphStyle(
    "Subheading",
    fontName="Helvetica-Bold",
    fontSize=10.5,
    leading=13,
    textColor=BLUE,
    spaceBefore=3,
    spaceAfter=4,
)
SMALL_NOTE = ParagraphStyle(
    "SmallNote",
    parent=BODY_SMALL,
    textColor=MUTED,
    fontSize=7,
    leading=9,
)
LINK_STYLE = ParagraphStyle(
    "Link",
    parent=BODY_SMALL,
    textColor=BLUE,
)

CONTENTS = [
    ("1. Problem statement and objectives", 3, "section1"),
    ("2. Project summary and workflow", 4, "section2"),
    ("3. Requirements summary", 5, "section3"),
    ("4. Dataset, CSV sample and data dictionary", 6, "section4"),
    ("5. Data quality issues and cleaning log", 7, "section5"),
    ("6. Data model: single-table schema", 8, "section6"),
    ("7. SQL analysis results", 9, "section7"),
    ("8. KPIs and charts", 11, "section8"),
    ("9. Dashboard pages and interactions", 14, "section9"),
    ("10. Insights and interpretation", 15, "section10"),
    ("11. Targets, limitations and future work", 15, "section11"),
    ("12. Links and repository structure", 16, "section12"),
]

RAW_DICTIONARY = [
    ("Ticket_ID", "Unique identifier assigned to each help-desk ticket."),
    ("Employee_ID", "Identifier for the employee who submitted the ticket."),
    ("Employee_Name", "Name of the employee who submitted the ticket."),
    ("Department", "Business department associated with the employee."),
    ("Ticket_Category", "High-level issue category, such as Software or Hardware."),
    ("Ticket_Subcategory", "More specific issue type within the category."),
    ("Priority", "Ticket urgency: Critical, High, Medium or Low."),
    ("Ticket_Status", "Current state: Open, In Progress, Resolved or Closed."),
    ("Created_Date", "Timestamp when the ticket was created."),
    ("First_Response_Date", "Timestamp of the first support response, when available."),
    ("Resolved_Date", "Timestamp when the issue was resolved, when available."),
    ("Closed_Date", "Timestamp when the ticket was closed, when available."),
    ("Assigned_Team", "Support team responsible for the ticket."),
    ("Assigned_Agent", "Support agent assigned to the ticket, when available."),
    ("Reopened_Count", "Number of times the ticket was reopened."),
    ("SLA_Hours", "Calendar-hour resolution target for the ticket priority."),
    ("Resolution_Hours", "Elapsed calendar hours from creation to resolution."),
    ("SLA_Status", "Whether a resolved ticket met or breached its SLA target."),
    ("Feedback_Rating", "Employee feedback score, when supplied."),
]

CLEAN_SCHEMA = [
    ("Ticket_ID", "Text", "Ticket identifier; one row per retained ticket."),
    ("Employee_ID", "Text", "Employee identifier."),
    ("Employee_Name", "Text", "Submitting employee name."),
    ("Department", "Text", "Department; missing values are labelled Unknown."),
    ("Ticket_Category", "Text", "High-level issue category."),
    ("Ticket_Subcategory", "Text", "Specific issue type."),
    ("Priority", "Text", "Critical, High, Medium or Low."),
    ("Ticket_Status", "Text", "Open, In Progress, Resolved or Closed."),
    ("Created_Date", "Timestamp", "Ticket creation timestamp."),
    ("First_Response_Date", "Timestamp", "First response; may be missing."),
    ("Resolved_Date", "Timestamp", "Resolution timestamp; may be missing."),
    ("Closed_Date", "Timestamp", "Closure timestamp; may be missing."),
    ("Assigned_Team", "Text", "Responsible support team."),
    ("Assigned_Agent", "Text", "Assigned agent; missing values are Unassigned."),
    ("Reopened_Count", "Integer", "Number of reopen events."),
    ("SLA_Hours", "Integer", "Priority-based SLA target in calendar hours."),
    ("Resolution_Hours", "Decimal", "Elapsed time to resolution; null when unresolved."),
    ("SLA_Status", "Text", "Met or Breached for resolved and closed tickets."),
    ("Feedback_Rating", "Decimal", "Feedback score; may be missing."),
    ("Open_Age_Hours", "Decimal", "Age at the fixed 2026-12-01 analysis date for open tickets."),
    ("Is_Overdue", "Boolean", "Whether an unresolved ticket exceeded its SLA target."),
    ("Created_Day", "Text", "Weekday name derived from Created_Date."),
    ("Is_Weekend", "Boolean", "Whether Created_Date falls on Saturday or Sunday."),
    ("Is_Reopened", "Boolean", "True when Reopened_Count is greater than zero."),
    ("Created_Month", "YYYY-MM", "Month derived from Created_Date."),
]

CHARTS_BY_PAGE = {
    "01_tickets_by_priority.png": "Tickets by priority",
    "02_tickets_by_category.png": "Tickets by category",
    "03_monthly_ticket_trend.png": "Monthly ticket trend",
    "04_sla_met_vs_breached.png": "SLA met versus breached",
    "05_department_tickets.png": "Tickets by department",
    "06_avg_resolution_by_priority.png": "Average resolution time by priority",
    "07_ticket_status_distribution.png": "Ticket status distribution",
    "08_reopened_tickets_by_category.png": "Reopened tickets by category",
}


def load_project_data():
    required = [RAW_CSV, CLEAN_CSV, QUALITY_CSV]
    required.extend(CHARTS / name for name in CHARTS_BY_PAGE)
    missing = [path for path in required if not path.exists()]
    if missing:
        missing_list = ", ".join(str(path) for path in missing)
        raise FileNotFoundError(f"Required report inputs are missing: {missing_list}")

    raw = pd.read_csv(RAW_CSV)
    clean = pd.read_csv(CLEAN_CSV)
    quality = pd.read_csv(QUALITY_CSV)
    resolved = clean[clean["Ticket_Status"].isin(["Resolved", "Closed"])]
    unresolved = clean[clean["Ticket_Status"].isin(["Open", "In Progress"])]
    breached = resolved[resolved["SLA_Status"] == "Breached"]
    met = resolved[resolved["SLA_Status"] == "Met"]

    return {
        "raw": raw,
        "clean": clean,
        "quality": quality,
        "resolved": resolved,
        "unresolved": unresolved,
        "breached": breached,
        "met": met,
        "sla_rate": (len(breached) / len(resolved) * 100) if len(resolved) else 0,
        "avg_resolution": resolved["Resolution_Hours"].mean(),
        "reopened": int((clean["Reopened_Count"] > 0).sum()),
        "reopen_events": int(clean["Reopened_Count"].sum()),
        "weekend": int(clean["Is_Weekend"].sum()),
        "overdue": int(unresolved["Is_Overdue"].sum()),
    }


def paragraph(text, style=BODY):
    return Paragraph(str(text), style)


def web_link(url, label):
    return paragraph(
        f'<link href="{escape(url)}">{escape(label)}</link>',
        LINK_STYLE,
    )


def project_link_rows():
    links = [
        ("Repository", GITHUB_ROOT, "Akashyadav-96/IT_Helpdesk_Ticket_Analysis"),
        ("Live dashboard", GITHUB_PAGES, "GitHub Pages dashboard"),
        (
            "Walkthrough video",
            "https://raw.githubusercontent.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/main/reports/helpdesk_dashboard_demo.webm",
            "Play / download video",
        ),
        (
            "PDF report",
            f"{GITHUB_ROOT}/blob/main/reports/IT_Helpdesk_Project_Report.pdf",
            "Open the PDF report",
        ),
        (
            "Markdown report",
            f"{GITHUB_ROOT}/blob/main/reports/IT_Helpdesk_Project_Report.md",
            "Open the report source",
        ),
        (
            "README",
            f"{GITHUB_ROOT}/blob/main/README.md",
            "Project guide",
        ),
        (
            "Raw CSV",
            "https://raw.githubusercontent.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/main/data/raw/helpdesk_tickets.csv",
            "Open raw ticket data",
        ),
        (
            "Cleaned CSV",
            "https://raw.githubusercontent.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/main/data/processed/helpdesk_cleaned.csv",
            "Open cleaned ticket data",
        ),
        (
            "Quality log",
            "https://raw.githubusercontent.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/main/reports/data_quality_report.csv",
            "Open cleaning log",
        ),
        (
            "SQL analyses",
            f"{GITHUB_ROOT}/tree/main/sql",
            "Open SQL folder",
        ),
        (
            "Power BI files",
            f"{GITHUB_ROOT}/tree/main/powerbi",
            "Open Power BI folder",
        ),
        (
            "Analysis notebook",
            f"{GITHUB_ROOT}/blob/main/notebooks/IT_Helpdesk_Analysis.ipynb",
            "Open the notebook",
        ),
        (
            "Project docs",
            f"{GITHUB_ROOT}/tree/main/docs",
            "Open documentation folder",
        ),
        (
            "PDF builder",
            f"{GITHUB_ROOT}/blob/main/build_project_report.py",
            "build_project_report.py",
        ),
    ]
    rows = [["Resource", "Open link", "Resource", "Open link"]]
    for index in range(0, len(links), 2):
        first = links[index]
        second = links[index + 1]
        rows.append(
            [
                first[0],
                web_link(first[1], first[2]),
                second[0],
                web_link(second[1], second[2]),
            ]
        )
    return rows


def draw_paragraph(pdf, text, x, top, width, style=BODY, gap=5):
    item = paragraph(text, style)
    _, height = item.wrap(width, PAGE_H)
    item.drawOn(pdf, x, top - height)
    return top - height - gap


def draw_label(pdf, text, x, top, style=SUBHEADING):
    return draw_paragraph(pdf, text, x, top, CONTENT_W, style, gap=4)


def cell(value, small=False, header=False):
    if isinstance(value, Paragraph):
        return value
    style = TABLE_HEADER_SMALL if small and header else TABLE_HEADER if header else TABLE_SMALL if small else TABLE_CELL
    return paragraph(escape(str(value)), style)


def draw_table(pdf, rows, x, top, widths, small=False, gap=8):
    formatted = [
        [cell(value, small=small, header=(row_index == 0)) for value in row]
        for row_index, row in enumerate(rows)
    ]
    result = Table(formatted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    _, height = result.wrapOn(pdf, sum(widths), PAGE_H)
    result.drawOn(pdf, x, top - height)
    return top - height - gap


def draw_bullets(pdf, items, x, top, width=CONTENT_W, style=BODY, gap=3):
    y = top
    for item in items:
        y = draw_paragraph(pdf, f"- {escape(str(item))}", x, y, width, style, gap)
    return y


def draw_footer(pdf, page):
    pdf.saveState()
    pdf.setStrokeColor(BORDER)
    pdf.setLineWidth(0.6)
    pdf.line(MARGIN, 34, PAGE_W - MARGIN, 34)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 7.5)
    pdf.drawString(MARGIN, 21, "IT Help-Desk Ticket Analysis | Synthetic dataset")
    pdf.drawRightString(PAGE_W - MARGIN, 21, f"Page {page} of {TOTAL_PAGES}")
    pdf.restoreState()


def start_page(pdf, page, section_title=None, section_number=None):
    pdf.bookmarkPage(f"page{page}")
    pdf.saveState()
    pdf.setFillColor(NAVY)
    pdf.rect(0, PAGE_H - 25, PAGE_W, 25, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 8.5)
    pdf.drawString(MARGIN, PAGE_H - 17, "IT HELP-DESK TICKET ANALYSIS")
    pdf.restoreState()
    draw_footer(pdf, page)

    top = PAGE_H - 52
    if section_title:
        if section_number is not None:
            destination = f"section{section_number}"
            pdf.bookmarkPage(destination)
            pdf.addOutlineEntry(section_title, destination, 0, False)
        top = draw_paragraph(pdf, section_title, MARGIN, top, CONTENT_W, SECTION_TITLE, gap=7)
    return top


def finish_page(pdf, page, bottom):
    if bottom < BOTTOM_LIMIT:
        raise ValueError(f"Page {page} content crossed the footer (y={bottom:.1f}).")
    pdf.showPage()


def draw_kpi_card(pdf, x, top, width, height, label, value, alert=False):
    pdf.saveState()
    pdf.setFillColor(colors.white)
    pdf.setStrokeColor(BORDER)
    pdf.roundRect(x, top - height, width, height, 7, fill=1, stroke=1)
    pdf.setFillColor(RED if alert else NAVY)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawCentredString(x + width / 2, top - 20, str(value))
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 7)
    pdf.drawCentredString(x + width / 2, top - 33, label)
    pdf.restoreState()


def draw_chart_card(pdf, filename, title, x, top, width, height):
    path = CHARTS / filename
    if not path.exists():
        raise FileNotFoundError(f"Required chart is missing: {path}")
    pdf.saveState()
    pdf.setFillColor(colors.white)
    pdf.setStrokeColor(BORDER)
    pdf.roundRect(x, top - height, width, height, 6, fill=1, stroke=1)
    pdf.setFillColor(NAVY)
    pdf.setFont("Helvetica-Bold", 8.5)
    pdf.drawString(x + 9, top - 16, title)
    image = Image(str(path))
    scale = min((width - 16) / image.imageWidth, (height - 31) / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    image.drawOn(
        pdf,
        x + (width - image.drawWidth) / 2,
        top - 25 - image.drawHeight,
    )
    pdf.restoreState()


def draw_cover(pdf, data):
    pdf.bookmarkPage("page1")
    pdf.addOutlineEntry("Project overview", "page1", 0, False)
    pdf.saveState()
    pdf.setFillColor(NAVY)
    pdf.rect(0, PAGE_H - 185, PAGE_W, 185, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 25)
    pdf.drawCentredString(PAGE_W / 2, PAGE_H - 79, "IT HELP-DESK TICKET ANALYSIS")
    pdf.setFont("Helvetica", 13)
    pdf.drawCentredString(PAGE_W / 2, PAGE_H - 108, "Project overview and SLA dashboard")
    pdf.setFillColor(colors.HexColor("#DCEAF7"))
    pdf.setFont("Helvetica", 9)
    pdf.drawCentredString(PAGE_W / 2, PAGE_H - 135, "Operations, IT and Supply Chain | June-November 2026")
    pdf.restoreState()

    y = PAGE_H - 207
    project_rows = [
        ["Project detail", "Description"],
        ["Student", "Akash Yadav | Roll No. 2500320100126"],
        ["Programme", "B.Tech CSE, 2nd Year (Data Analytics)"],
        ["Course / role", "Data Analyst"],
        ["Dataset", f"{len(data['raw']):,} raw records; {len(data['clean']):,} validated tickets"],
        ["Methods", "Python, Pandas, ReportLab, Oracle SQL, Power BI and Streamlit"],
        ["Report generated", datetime.now().strftime("%d %B %Y")],
    ]
    y = draw_table(pdf, project_rows, MARGIN, y, [112, CONTENT_W - 112])
    y = draw_label(pdf, "Project links", MARGIN, y)
    y = draw_table(
        pdf,
        project_link_rows(),
        MARGIN,
        y,
        [68, 187, 68, CONTENT_W - 323],
        small=True,
        gap=8,
    )
    y = draw_label(pdf, "Overview", MARGIN, y, SUBHEADING)
    overview = (
        "This project reviews a six-month synthetic IT help-desk export to describe ticket "
        "volume, resolution time, SLA compliance, reopen activity and data quality. The raw "
        "records are cleaned into a separate analytical CSV, then summarized with Python, "
        "Oracle SQL scripts and interactive dashboards. Results are descriptive, not live "
        "enterprise performance or forecasts."
    )
    y = draw_paragraph(pdf, overview, MARGIN, y, CONTENT_W, BODY, gap=10)

    metrics = [
        ("Total tickets", f"{len(data['clean']):,}", False),
        ("Resolved / closed", f"{len(data['resolved']):,}", False),
        ("Overdue open tickets", f"{data['overdue']:,}", True),
        ("SLA breach rate", f"{data['sla_rate']:.2f}%", True),
        ("Reopened tickets", f"{data['reopened']:,}", False),
        ("Weekend created", f"{data['weekend']:,}", False),
    ]
    gap = 9
    card_width = (CONTENT_W - 2 * gap) / 3
    card_height = 43
    for index, (label, value, alert) in enumerate(metrics):
        row, col = divmod(index, 3)
        top = y - row * (card_height + 8)
        draw_kpi_card(
            pdf,
            MARGIN + col * (card_width + gap),
            top,
            card_width,
            card_height,
            label,
            value,
            alert,
        )

    note_y = y - 2 * (card_height + 8) - 7
    note = (
        "<b>Scope note:</b> Ticket records are synthetic. SLA is calculated in calendar "
        "hours; the fixed backlog reference date is 1 December 2026."
    )
    final_y = draw_paragraph(pdf, note, MARGIN, note_y, CONTENT_W, SMALL_NOTE, gap=0)
    if final_y < BOTTOM_LIMIT:
        raise ValueError(f"Cover content crossed the footer (y={final_y:.1f}).")
    draw_footer(pdf, 1)
    pdf.showPage()


def draw_contents(pdf):
    y = start_page(pdf, 2, "Contents")
    y = draw_paragraph(
        pdf,
        "The report starts with the project question, documents the data and methods, "
        "then presents results, dashboards and recommendations.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
        gap=14,
    )
    for title, page, destination in CONTENTS:
        row_top = y
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(MARGIN + 2, row_top - 11, title)
        page_text = str(page)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawRightString(PAGE_W - MARGIN - 2, row_top - 11, page_text)
        label_width = pdf.stringWidth(title, "Helvetica", 9)
        page_width = pdf.stringWidth(page_text, "Helvetica-Bold", 9)
        x1 = MARGIN + 9 + label_width
        x2 = PAGE_W - MARGIN - 8 - page_width
        if x2 > x1:
            pdf.saveState()
            pdf.setStrokeColor(BORDER)
            pdf.setDash([1, 2], 0)
            pdf.line(x1, row_top - 12, x2, row_top - 12)
            pdf.restoreState()
        pdf.linkRect(
            "",
            destination,
            (MARGIN, row_top - 20, PAGE_W - MARGIN, row_top + 2),
            relative=0,
            thickness=0,
        )
        y -= 31

    note = (
        "Page numbers refer to the printed report pages. Section 7 continues on page 10; "
        "Section 8 spans pages 11-13."
    )
    draw_paragraph(pdf, note, MARGIN, y - 5, CONTENT_W, SMALL_NOTE, gap=0)
    pdf.showPage()


def draw_problem_statement(pdf, data):
    y = start_page(pdf, 3, "1. Problem statement and objectives", 1)
    y = draw_label(pdf, "Background and business problem", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "Teams depend on internal software, networks and devices to keep daily work running. "
        "When ticket records are not summarized consistently, managers cannot easily see "
        "where demand is growing, which priorities miss their targets, or how much work "
        "returns after a ticket is closed. Duplicate rows, missing fields and invalid "
        "timestamps can further distort those measures.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Problem statement", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "The project turns a synthetic help-desk export into a validated analytical dataset "
        "and a set of consistent operational summaries. It focuses on ticket workload, "
        "resolution time, SLA performance, reopened cases, unresolved backlog and data quality.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Business questions", MARGIN, y)
    questions = [
        "How many tickets arrive, and how does demand vary by month, priority, category and department?",
        "What proportion of resolved and closed tickets breach the priority-based SLA?",
        "How does average resolution time differ by priority?",
        "How many tickets remain unresolved or are reopened?",
        "Which source-data issues need correction or explicit handling?",
    ]
    y = draw_bullets(pdf, questions, MARGIN + 5, y, CONTENT_W - 5, BODY_SMALL, gap=3)
    y = draw_label(pdf, "Objectives and measures of completion", MARGIN, y)
    objectives = [
        ["ID", "Objective", "Measure of completion"],
        ["O1", "Inspect and preserve the source export", f"{len(data['raw']):,} raw rows and 19 source fields"],
        ["O2", "Create a validated analytical copy", f"{len(data['clean']):,} clean ticket rows"],
        ["O3", "Describe operational patterns", "Reconciled counts, KPIs and eight charts"],
        ["O4", "Provide queryable SQL analysis", "Oracle DDL, views and analysis scripts"],
        ["O5", "Present interactive results", "GitHub Pages dashboard and local Streamlit app"],
    ]
    y = draw_table(pdf, objectives, MARGIN, y, [38, 205, CONTENT_W - 243])
    finish_page(pdf, 3, y)


def draw_workflow(pdf, data):
    y = start_page(pdf, 4, "2. Project summary and workflow", 2)
    y = draw_paragraph(
        pdf,
        f"The pipeline starts with {len(data['raw']):,} raw records and retains "
        f"{len(data['clean']):,} validated tickets for descriptive analysis. Source data "
        "is kept separate from the cleaned analytical copy so that cleaning decisions remain auditable.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    workflow = [
        ["Stage", "Work performed", "Output"],
        ["1. Inspect", "Review field types, missing values, duplicates and date order.", "Source profile and quality checks"],
        ["2. Clean", "Remove duplicate IDs and invalid rows; preserve missing dates.", "Clean ticket CSV"],
        ["3. Derive", "Calculate resolution, open age, SLA, weekend and reopen fields.", "Analysis-ready columns"],
        ["4. Analyze", "Group tickets by status, month, priority, category and department.", "KPI tables and charts"],
        ["5. Query", "Provide Oracle table definitions, views and analytical SQL.", "SQL scripts"],
        ["6. Present", "Publish a static dashboard and provide a local Streamlit app.", "GitHub Pages and app.py"],
    ]
    y = draw_table(pdf, workflow, MARGIN, y, [68, 265, CONTENT_W - 333])
    y = draw_label(pdf, "Reconciliation approach", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "The summary counts in this report are reproduced from the cleaned CSV using the "
        "same filters and formulas documented in the SQL and KPI definitions. Oracle SQL "
        "scripts are supplied for execution in an Oracle environment; the PDF build itself "
        "does not connect to a live database.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Key outputs", MARGIN, y)
    outputs = [
        "Raw and processed CSV files remain separate.",
        "Cleaning issues and actions are logged in reports/data_quality_report.csv.",
        "Charts are stored in reports/charts and reused by this PDF.",
        "The public GitHub Pages dashboard and its recorded walkthrough use the same interface.",
    ]
    y = draw_bullets(pdf, outputs, MARGIN + 5, y, CONTENT_W - 5, BODY_SMALL)
    finish_page(pdf, 4, y)


def draw_requirements(pdf):
    y = start_page(pdf, 5, "3. Requirements summary", 3)
    y = draw_paragraph(
        pdf,
        "The project requirements cover a reproducible data workflow, consistent measures "
        "and usable outputs. Status below reflects files present in this repository.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    requirements = [
        ["ID", "Requirement", "Evidence / status"],
        ["FR1", "Load and profile source ticket CSV.", "Implemented: raw CSV and analysis notebook"],
        ["FR2", "Document cleaning while retaining the source.", "Implemented: processed CSV and quality log"],
        ["FR3", "Calculate descriptive KPIs and visual summaries.", "Implemented: analysis outputs and eight charts"],
        ["FR4", "Provide a relational SQL schema and analysis queries.", "Implemented: Oracle DDL, views and SQL scripts"],
        ["FR5", "Provide Power BI definitions and build guidance.", "Implemented: DAX measures and dashboard instructions"],
        ["FR6", "Provide an interactive browser dashboard.", "Implemented: GitHub Pages and Streamlit versions"],
        ["FR7", "State dataset and SLA limitations.", "Implemented: report and KPI definitions"],
    ]
    y = draw_table(pdf, requirements, MARGIN, y, [38, 226, CONTENT_W - 264])
    y = draw_label(pdf, "Non-functional considerations", MARGIN, y)
    qualities = [
        "Repeatability: dataset generation uses a fixed random seed.",
        "Traceability: raw data, cleaned data and quality actions are separate files.",
        "Consistency: SLA uses calendar hours and the same priority targets throughout.",
        "Interpretability: all results are descriptive and the dataset is identified as synthetic.",
    ]
    y = draw_bullets(pdf, qualities, MARGIN + 5, y, CONTENT_W - 5, BODY)
    finish_page(pdf, 5, y)


def format_csv_value(value):
    if pd.isna(value):
        return "NULL"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def draw_dataset_page(pdf, data):
    y = start_page(pdf, 6, "4. Dataset, CSV sample and data dictionary", 4)
    raw = data["raw"]
    y = draw_paragraph(
        pdf,
        f"The raw file has {len(raw):,} rows and {len(raw.columns)} source columns. "
        "The sample below is taken from the raw CSV; NULL denotes a missing source value.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "CSV sample (selected columns)", MARGIN, y)
    sample_columns = [
        "Ticket_ID",
        "Department",
        "Ticket_Category",
        "Priority",
        "Ticket_Status",
        "Created_Date",
        "Resolution_Hours",
    ]
    sample_rows = [[
        "Ticket ID",
        "Department",
        "Category",
        "Priority",
        "Status",
        "Created",
        "Resolution h",
    ]]
    for _, row in raw[sample_columns].head(4).iterrows():
        sample_rows.append([format_csv_value(row[column]) for column in sample_columns])
    y = draw_table(
        pdf,
        sample_rows,
        MARGIN,
        y,
        [49, 68, 103, 47, 60, 106, CONTENT_W - 433],
        small=True,
        gap=8,
    )
    y = draw_label(pdf, "Raw CSV data dictionary", MARGIN, y)
    dictionary = [["Field", "Meaning"]] + [list(item) for item in RAW_DICTIONARY]
    y = draw_table(pdf, dictionary, MARGIN, y, [142, CONTENT_W - 142], small=True, gap=3)
    finish_page(pdf, 6, y)


def draw_quality_page(pdf, data):
    y = start_page(pdf, 7, "5. Data quality issues and cleaning log", 5)
    quality = data["quality"]
    issue_counts = quality["Issue_Type"].value_counts()
    y = draw_paragraph(
        pdf,
        f"The CSV quality log contains {len(quality)} issue records across "
        f"{issue_counts.size} issue types. Some issue records refer to the same ticket; "
        "the log count is not a count of unique affected tickets.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Issue log by type", MARGIN, y)
    issue_rows = [["Issue type", "Rows", "Treatment"]]
    treatment = {
        "Duplicate Ticket_ID": "Remove duplicate row; retain first record",
        "Missing Closed_Date": "Retain as NULL; do not invent a date",
        "Missing Department": "Label as Unknown",
        "Missing Assigned_Agent": "Label as Unassigned",
        "Invalid Priority/Status": "Exclude invalid record",
        "Invalid Created_Date": "Exclude invalid record",
        "Invalid Date Sequence": "Exclude invalid record",
    }
    for issue_type, count in issue_counts.items():
        issue_rows.append([issue_type, str(int(count)), treatment.get(issue_type, "See CSV action log")])
    y = draw_table(pdf, issue_rows, MARGIN, y, [155, 44, CONTENT_W - 199])
    y = draw_label(pdf, "Cleaning log summary", MARGIN, y)
    actions = [
        ["Action", "Rows", "Decision"],
        ["Duplicate ticket rows removed", "15", "Keep one record per Ticket_ID"],
        ["Invalid records excluded", "10", "Exclude invalid priority/status or date sequence"],
        ["Missing Closed_Date", "10", "Retain NULL; no date fabrication"],
        ["Missing Department", "6", "Use Unknown"],
        ["Missing Assigned_Agent", "5", "Use Unassigned"],
    ]
    y = draw_table(pdf, actions, MARGIN, y, [150, 44, CONTENT_W - 194])
    y = draw_label(pdf, "Reconciliation", MARGIN, y)
    y = draw_paragraph(
        pdf,
        f"{len(data['raw']):,} raw rows - 15 duplicate rows - 10 invalid rows = "
        f"{len(data['clean']):,} clean tickets. Missing dates are retained rather than "
        "fabricated; category and assignment gaps are explicitly labelled.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    finish_page(pdf, 7, y)


def draw_schema_page(pdf):
    y = start_page(pdf, 8, "6. Data model: single-table schema", 6)
    y = draw_paragraph(
        pdf,
        "The cleaned analytical CSV is a flat, one-row-per-ticket table. It retains the "
        "19 source fields and adds six derived fields for analysis. This is the CSV schema; "
        "the Oracle scripts separately normalize entities into related tables.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "HELPDESK_TICKETS analytical table", MARGIN, y)
    schema_rows = [["Field", "Type", "Definition / rule"]] + [list(row) for row in CLEAN_SCHEMA]
    y = draw_table(
        pdf,
        schema_rows,
        MARGIN,
        y,
        [128, 83, CONTENT_W - 211],
        small=True,
        gap=4,
    )
    y = draw_paragraph(
        pdf,
        "Primary analytical grain: one validated Ticket_ID per row. Date fields use local "
        "synthetic timestamps; duration measures use calendar hours.",
        MARGIN,
        y,
        CONTENT_W,
        SMALL_NOTE,
    )
    finish_page(pdf, 8, y)


def draw_sql_results_page(pdf, data):
    y = start_page(pdf, 9, "7. SQL analysis results", 7)
    y = draw_paragraph(
        pdf,
        "The SQL scripts answer the project questions using counts, grouped summaries and "
        "calendar-hour calculations. The figures below are reproduced from the cleaned CSV "
        "using those same definitions; this report build does not claim a live Oracle session.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Operational query results", MARGIN, y)
    clean = data["clean"]
    result_rows = [
        ["SQL question", "Result"],
        ["Total validated tickets", f"{len(clean):,}"],
        ["Resolved or closed tickets", f"{len(data['resolved']):,}"],
        ["Open or in-progress tickets", f"{len(data['unresolved']):,}"],
        ["Overdue unresolved tickets at 2026-12-01", f"{data['overdue']:,}"],
        ["Tickets reopened at least once", f"{data['reopened']:,} ({data['reopen_events']:,} reopen events)"],
        ["Weekend-created tickets", f"{data['weekend']:,} ({data['weekend'] / len(clean) * 100:.2f}%)"],
    ]
    y = draw_table(pdf, result_rows, MARGIN, y, [315, CONTENT_W - 315])

    y = draw_label(pdf, "Ticket volume by priority", MARGIN, y)
    priority_order = ["Critical", "High", "Medium", "Low"]
    priority_counts = clean["Priority"].value_counts()
    priority_rows = [["Priority", "Tickets", "Share"]]
    for priority in priority_order:
        count = int(priority_counts.get(priority, 0))
        priority_rows.append([priority, str(count), f"{count / len(clean) * 100:.2f}%"])
    y = draw_table(pdf, priority_rows, MARGIN, y, [170, 140, CONTENT_W - 310])

    y = draw_label(pdf, "Monthly ticket volume", MARGIN, y)
    month_counts = clean["Created_Month"].value_counts().sort_index()
    month_rows = [["Month", "Tickets"]] + [
        [month, str(int(count))] for month, count in month_counts.items()
    ]
    y = draw_table(pdf, month_rows, MARGIN, y, [180, CONTENT_W - 180], small=True, gap=4)
    finish_page(pdf, 9, y)


def draw_sql_sla_page(pdf, data):
    y = start_page(pdf, 10, "7. SQL analysis results (continued)")
    resolved = data["resolved"]
    priority_order = ["Critical", "High", "Medium", "Low"]
    y = draw_label(pdf, "SLA performance by priority", MARGIN, y)
    sla_rows = [["Priority", "Target", "Resolved", "Met", "Breached", "Breach rate", "Avg h"]]
    for priority in priority_order:
        group = resolved[resolved["Priority"] == priority]
        breached = int((group["SLA_Status"] == "Breached").sum())
        met = int((group["SLA_Status"] == "Met").sum())
        rate = breached / len(group) * 100 if len(group) else 0
        average = group["Resolution_Hours"].mean()
        target = int(group["SLA_Hours"].iloc[0]) if len(group) else 0
        sla_rows.append([
            priority,
            f"{target} h",
            str(len(group)),
            str(met),
            str(breached),
            f"{rate:.2f}%",
            f"{average:.2f}",
        ])
    y = draw_table(
        pdf,
        sla_rows,
        MARGIN,
        y,
        [77, 54, 60, 53, 65, 92, CONTENT_W - 401],
        small=True,
    )
    y = draw_paragraph(
        pdf,
        f"Overall: {len(resolved):,} resolved/closed tickets, {len(data['met']):,} met SLA, "
        f"{len(data['breached']):,} breached SLA ({data['sla_rate']:.2f}%). "
        "A breach is Resolution_Hours greater than SLA_Hours.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    y = draw_label(pdf, "Unresolved backlog at the analysis date", MARGIN, y)
    overdue_rows = [["Status", "Open tickets", "Overdue", "Within SLA"]]
    unresolved = data["unresolved"]
    for status in ["Open", "In Progress"]:
        group = unresolved[unresolved["Ticket_Status"] == status]
        overdue = int(group["Is_Overdue"].sum())
        overdue_rows.append([status, str(len(group)), str(overdue), str(len(group) - overdue)])
    y = draw_table(pdf, overdue_rows, MARGIN, y, [150, 115, 115, CONTENT_W - 380])
    y = draw_label(pdf, "Top categories and departments", MARGIN, y)
    top_category = data["clean"]["Ticket_Category"].value_counts().head(5)
    top_department = data["clean"]["Department"].value_counts().head(5)
    top_rows = [["Rank", "Category", "Tickets", "Department", "Tickets"]]
    for index in range(5):
        category = top_category.index[index]
        department = top_department.index[index]
        top_rows.append([
            str(index + 1),
            category,
            str(int(top_category.iloc[index])),
            department,
            str(int(top_department.iloc[index])),
        ])
    y = draw_table(pdf, top_rows, MARGIN, y, [38, 152, 64, 170, CONTENT_W - 424], small=True)
    note = (
        "SQL source files: 03_sla_analysis.sql and 04_ticket_analysis.sql. "
        "SLA targets are Critical 2h, High 4h, Medium 8h and Low 24h."
    )
    y = draw_paragraph(pdf, note, MARGIN, y, CONTENT_W, SMALL_NOTE)
    finish_page(pdf, 10, y)


def draw_kpi_charts_page(pdf, data):
    y = start_page(pdf, 11, "8. KPIs and charts", 8)
    metrics = [
        ("Clean tickets", f"{len(data['clean']):,}", False),
        ("Resolved / closed", f"{len(data['resolved']):,}", False),
        ("Open / in progress", f"{len(data['unresolved']):,}", False),
        ("Average resolution", f"{data['avg_resolution']:.2f} h", False),
        ("SLA breach rate", f"{data['sla_rate']:.2f}%", True),
        ("Reopened tickets", f"{data['reopened']:,}", False),
    ]
    gap = 8
    card_width = (CONTENT_W - 2 * gap) / 3
    card_height = 42
    for index, (label, value, alert) in enumerate(metrics):
        row, col = divmod(index, 3)
        draw_kpi_card(
            pdf,
            MARGIN + col * (card_width + gap),
            y - row * (card_height + 7),
            card_width,
            card_height,
            label,
            value,
            alert,
        )
    chart_top = y - 2 * (card_height + 7) - 14
    chart_gap = 10
    chart_width = (CONTENT_W - chart_gap) / 2
    draw_chart_card(
        pdf,
        "01_tickets_by_priority.png",
        CHARTS_BY_PAGE["01_tickets_by_priority.png"],
        MARGIN,
        chart_top,
        chart_width,
        252,
    )
    draw_chart_card(
        pdf,
        "02_tickets_by_category.png",
        CHARTS_BY_PAGE["02_tickets_by_category.png"],
        MARGIN + chart_width + chart_gap,
        chart_top,
        chart_width,
        252,
    )
    note_y = chart_top - 266
    note_y = draw_paragraph(
        pdf,
        "Resolution time is averaged only for resolved and closed tickets. "
        "SLA breach percentage uses resolved/closed tickets as its denominator.",
        MARGIN,
        note_y,
        CONTENT_W,
        SMALL_NOTE,
    )
    finish_page(pdf, 11, note_y)


def draw_trend_charts_page(pdf):
    y = start_page(pdf, 12, "8. KPIs and charts (continued)")
    draw_chart_card(
        pdf,
        "03_monthly_ticket_trend.png",
        CHARTS_BY_PAGE["03_monthly_ticket_trend.png"],
        MARGIN,
        y,
        CONTENT_W,
        245,
    )
    lower_top = y - 258
    chart_gap = 10
    chart_width = (CONTENT_W - chart_gap) / 2
    draw_chart_card(
        pdf,
        "04_sla_met_vs_breached.png",
        CHARTS_BY_PAGE["04_sla_met_vs_breached.png"],
        MARGIN,
        lower_top,
        chart_width,
        250,
    )
    draw_chart_card(
        pdf,
        "06_avg_resolution_by_priority.png",
        CHARTS_BY_PAGE["06_avg_resolution_by_priority.png"],
        MARGIN + chart_width + chart_gap,
        lower_top,
        chart_width,
        250,
    )
    finish_page(pdf, 12, lower_top - 258)


def draw_operations_charts_page(pdf):
    y = start_page(pdf, 13, "8. KPIs and charts (continued)")
    chart_gap = 10
    chart_width = (CONTENT_W - chart_gap) / 2
    chart_height = 280
    second_row_top = y - chart_height - 12
    charts = [
        ("05_department_tickets.png", CHARTS_BY_PAGE["05_department_tickets.png"], MARGIN, y),
        (
            "07_ticket_status_distribution.png",
            CHARTS_BY_PAGE["07_ticket_status_distribution.png"],
            MARGIN + chart_width + chart_gap,
            y,
        ),
        (
            "08_reopened_tickets_by_category.png",
            CHARTS_BY_PAGE["08_reopened_tickets_by_category.png"],
            MARGIN,
            second_row_top,
        ),
    ]
    for filename, title, x, top in charts:
        draw_chart_card(pdf, filename, title, x, top, chart_width, chart_height)
    note_top = second_row_top - chart_height - 15
    draw_paragraph(
        pdf,
        "Chart source: the validated processed CSV. Category and department counts include "
        "the Unknown department label where the source department was missing.",
        MARGIN,
        note_top,
        CONTENT_W,
        SMALL_NOTE,
    )
    finish_page(pdf, 13, note_top - 25)


def draw_dashboard_page(pdf, data):
    y = start_page(pdf, 14, "9. Dashboard pages and interactions", 9)
    y = draw_label(pdf, "Public GitHub Pages dashboard", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "The public dashboard is a static HTML page published from deploy/index.html. "
        "It presents six portfolio KPIs, interactive slicers and eight charts. "
        "The accompanying video records this same public interface.",
        MARGIN,
        y,
        CONTENT_W,
        BODY,
    )
    interactions = [
        ["Control / view", "Behavior"],
        ["Month", "Filter tickets to one month or All Months."],
        ["Priority", "Limit the portfolio to Critical, High, Medium or Low."],
        ["Department", "Filter by department, including Unknown."],
        ["Category and status", "Filter ticket category and current ticket status."],
        ["Reset Filters", "Restore all filter values and the full 990-ticket portfolio."],
        ["Charts", "Compare priority, category, month, SLA, department, resolution, status and reopen patterns."],
    ]
    y = draw_table(pdf, interactions, MARGIN, y, [148, CONTENT_W - 148])
    y = draw_label(pdf, "Local Streamlit dashboard", MARGIN, y)
    streamlit_views = [
        ["Tab", "Contents"],
        ["Portfolio overview", "KPI cards; ticket distributions by priority and category."],
        ["SLA and trends", "Monthly volume, SLA status and average resolution by priority."],
        ["Ticket operations", "Department, status and reopened-ticket analysis."],
    ]
    y = draw_table(pdf, streamlit_views, MARGIN, y, [152, CONTENT_W - 152])
    y = draw_paragraph(
        pdf,
        "The GitHub Pages and Streamlit dashboards are two presentations of the same "
        "processed dataset, but their layouts differ. The live link and recorded walkthrough "
        "in this report refer to the GitHub Pages version. The November filter returns "
        "147 tickets; Reset Filters restores 990.",
        MARGIN,
        y,
        CONTENT_W,
        BODY_SMALL,
    )
    finish_page(pdf, 14, y)


def draw_insights_limits_page(pdf, data):
    y = start_page(pdf, 15, "10. Insights and interpretation", 10)
    clean = data["clean"]
    priority_resolved = data["resolved"].groupby("Priority")["Resolution_Hours"].mean()
    top_category = clean["Ticket_Category"].value_counts().idxmax()
    top_category_count = int(clean["Ticket_Category"].value_counts().max())
    top_department = clean["Department"].value_counts().idxmax()
    top_department_count = int(clean["Department"].value_counts().max())
    y = draw_bullets(
        pdf,
        [
            f"{top_category} is the largest category ({top_category_count} tickets); "
            f"{top_department} is the largest department ({top_department_count}).",
            f"Critical tickets have the highest SLA breach rate: "
            f"{(data['breached']['Priority'] == 'Critical').sum() / (data['resolved']['Priority'] == 'Critical').sum() * 100:.2f}%.",
            f"Low-priority tickets take the longest on average ({priority_resolved['Low']:.2f} hours); "
            "this remains within the 24-hour target on average.",
            f"{data['reopened']} tickets were reopened ({data['reopened'] / len(clean) * 100:.2f}%); "
            f"these account for {data['reopen_events']} reopen events.",
            f"{data['weekend']} tickets ({data['weekend'] / len(clean) * 100:.2f}%) were created on weekends.",
        ],
        MARGIN + 5,
        y,
        CONTENT_W - 5,
        BODY,
        gap=5,
    )

    section11 = "11. Targets, limitations and future work"
    destination = "section11"
    pdf.bookmarkPage(destination)
    pdf.addOutlineEntry(section11, destination, 0, False)
    y = draw_paragraph(pdf, section11, MARGIN, y - 3, CONTENT_W, SECTION_TITLE, gap=7)
    y = draw_label(pdf, "SLA targets", MARGIN, y)
    targets = [
        ["Priority", "Target (calendar hours)", "Observed breach rate"],
        ["Critical", "2", "34.33%"],
        ["High", "4", "27.14%"],
        ["Medium", "8", "22.52%"],
        ["Low", "24", "16.28%"],
    ]
    y = draw_table(pdf, targets, MARGIN, y, [145, 180, CONTENT_W - 325], small=True)
    y = draw_label(pdf, "Limitations", MARGIN, y)
    y = draw_bullets(
        pdf,
        [
            "The records are synthetic and do not represent verified enterprise performance.",
            "SLA duration uses elapsed calendar hours, not business-hour schedules.",
            "Results are descriptive; they are not causal explanations or predictive scores.",
            "Oracle scripts are supplied, but the report's results are cross-checked from the CSV.",
        ],
        MARGIN + 5,
        y,
        CONTENT_W - 5,
        BODY_SMALL,
        gap=2,
    )
    y = draw_label(pdf, "Future work", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "Connect a verified ITSM export; implement business-hour SLA calendars; validate "
        "required fields and timestamp order at ingestion; then schedule repeatable SQL and "
        "dashboard refreshes.",
        MARGIN,
        y,
        CONTENT_W,
        BODY_SMALL,
    )
    finish_page(pdf, 15, y)


def draw_links_structure_page(pdf):
    y = start_page(pdf, 16, "12. Links and repository structure", 12)
    y = draw_table(
        pdf,
        project_link_rows(),
        MARGIN,
        y,
        [68, 187, 68, CONTENT_W - 323],
        small=True,
    )
    y = draw_label(pdf, "Repository structure", MARGIN, y)
    structure = [
        ["Path", "Purpose"],
        ["app.py", "Local Streamlit analytics dashboard."],
        ["data/raw/", "Original synthetic ticket export."],
        ["data/processed/", "Validated analytical dataset."],
        ["notebooks/", "Executed data exploration and cleaning notebook."],
        ["sql/", "Oracle schema, views and analytical queries."],
        ["powerbi/", "DAX measures and dashboard build instructions."],
        ["deploy/", "Static GitHub Pages dashboard entry point."],
        ["reports/charts/", "Eight figures used in this PDF."],
        ["reports/", "PDF, Markdown, quality log, summary and demo video."],
        ["docs/", "Problem statement, KPI definitions and ER diagram."],
    ]
    y = draw_table(pdf, structure, MARGIN, y, [150, CONTENT_W - 150], small=True)
    y = draw_label(pdf, "Rebuild the PDF", MARGIN, y)
    y = draw_paragraph(
        pdf,
        "From the repository root, install requirements.txt and run "
        "<font name=\"Courier\">python build_project_report.py</font>.",
        MARGIN,
        y,
        CONTENT_W,
        BODY_SMALL,
    )
    finish_page(pdf, 16, y)


def build_report():
    data = load_project_data()
    pdf = canvas.Canvas(str(OUTPUT), pagesize=A4, pageCompression=0)
    pdf.setTitle("IT Help-Desk Ticket Analysis and SLA Dashboard")
    pdf.setAuthor("Akash Yadav")
    pdf.setSubject("Data analytics project report")

    draw_cover(pdf, data)
    draw_contents(pdf)
    draw_problem_statement(pdf, data)
    draw_workflow(pdf, data)
    draw_requirements(pdf)
    draw_dataset_page(pdf, data)
    draw_quality_page(pdf, data)
    draw_schema_page(pdf)
    draw_sql_results_page(pdf, data)
    draw_sql_sla_page(pdf, data)
    draw_kpi_charts_page(pdf, data)
    draw_trend_charts_page(pdf)
    draw_operations_charts_page(pdf)
    draw_dashboard_page(pdf, data)
    draw_insights_limits_page(pdf, data)
    draw_links_structure_page(pdf)
    pdf.save()

    content = OUTPUT.read_bytes()
    page_count = len(re.findall(rb"/Type\s*/Page\b", content))
    if page_count != TOTAL_PAGES:
        raise RuntimeError(
            f"Expected {TOTAL_PAGES} report pages, generated {page_count}."
        )
    if not content.startswith(b"%PDF-"):
        raise RuntimeError("Generated report is not a valid PDF.")
    print(f"Generated {OUTPUT} ({page_count} pages)")


if __name__ == "__main__":
    build_report()

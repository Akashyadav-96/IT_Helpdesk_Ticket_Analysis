# IT Help-Desk Ticket Analysis

A medium-level B.Tech Data Analytics project analyzing IT support operations, ticket resolution efficiency, SLA compliance, and data quality using **Python**, **Oracle SQL**, **Microsoft Power BI**, and an interactive **Streamlit** dashboard.

---

## 1. Project Overview
Organizations depend on responsive IT support to minimize downtime across Operations, Supply Chain, Sales, Finance, and HR. This project builds an end-to-end analytics pipeline over ~1,000 synthetic IT help-desk tickets spanning 6 months (`2026-06-01` to `2026-11-30`) to evaluate:
- Total ticket volume and category/department distribution
- Resolution time across priority levels
- SLA compliance and breach rates
- Reopened tickets, weekend demand, and unresolved backlog
- Data quality validation and cleaning

---

## 2. Tools & Technologies
- **Python 3** (`pandas`, `numpy`, `matplotlib`, `seaborn`, `reportlab`)
- **Jupyter Notebook** (`notebooks/IT_Helpdesk_Analysis.ipynb`)
- **Streamlit** interactive ticket analytics dashboard (`app.py`)
- **Oracle SQL** (`sql/01_create_tables.sql` – `05_create_views.sql`)
- **Microsoft Power BI** (DAX measures & dashboard design in `powerbi/`)
- **CSV Dataset** (`data/raw/helpdesk_tickets.csv`, `data/processed/helpdesk_cleaned.csv`)

---

## 3. Folder Structure
```text
IT_Helpdesk_Ticket_Analysis/
├── data/
│   ├── raw/helpdesk_tickets.csv          # Raw synthetic dataset (1,015 rows)
│   └── processed/helpdesk_cleaned.csv    # Cleaned dataset (990 rows)
├── deploy/
│   └── index.html                        # Static dashboard published to GitHub Pages
├── notebooks/
│   └── IT_Helpdesk_Analysis.ipynb        # Executed EDA, cleaning & visualisations
├── sql/
│   ├── 01_create_tables.sql              # Oracle DDL (5 normalized tables)
│   ├── 02_insert_sample_data.sql         # Sample master & ticket records
│   ├── 03_sla_analysis.sql               # SLA & overdue ticket queries
│   ├── 04_ticket_analysis.sql            # Operational & trend queries
│   └── 05_create_views.sql               # Power BI reporting views
├── reports/
│   ├── data_quality_report.csv          # Log of 46 detected data-quality issues
│   ├── analysis_summary.txt             # Executive KPI summary
│   ├── IT_Helpdesk_Project_Report.md   # Academic-style project report
│   ├── IT_Helpdesk_Project_Report.pdf   # Formatted report
│   ├── helpdesk_dashboard_demo.webm     # Recorded dashboard walkthrough
│   └── charts/                          # Figures used in the PDF report
├── powerbi/
│   ├── dashboard_measures.dax            # DAX measures matching Python/SQL KPIs
│   └── dashboard_instructions.md         # Step-by-step Power BI (.pbix) guide
├── docs/
│   ├── Problem_Statement.md              # Business problem & objectives
│   ├── KPI_Definitions.md                # Standardized KPI & SLA rules
│   └── ER_Diagram.md                     # Mermaid ER diagram for Oracle schema
├── generate_dataset.py                   # Reproducible dataset generator (seed=42)
├── build_project_report.py               # Rebuild the PDF report
├── requirements.txt                      # Python dependencies
├── .gitignore
└── README.md
```

---

## 4. Dataset & KPI Definitions
- **Raw Dataset:** 1,015 rows across 19 columns (`Ticket_ID`, `Employee_ID`, `Employee_Name`, `Department`, `Ticket_Category`, `Ticket_Subcategory`, `Priority`, `Ticket_Status`, `Created_Date`, `First_Response_Date`, `Resolved_Date`, `Closed_Date`, `Assigned_Team`, `Assigned_Agent`, `Reopened_Count`, `SLA_Hours`, `Resolution_Hours`, `SLA_Status`, `Feedback_Rating`).
- **SLA Targets (Calendar Hours):** Critical = `2h`, High = `4h`, Medium = `8h`, Low = `24h`.
- **Full KPI formulas:** See [docs/KPI_Definitions.md](docs/KPI_Definitions.md).

---

## 5. Database Schema (Oracle SQL)
The Oracle schema normalizes ticket data into 5 tables: `DEPARTMENTS`, `EMPLOYEES`, `SUPPORT_AGENTS`, `TICKETS`, and `TICKET_STATUS_HISTORY`, with primary keys, foreign keys, `NOT NULL` constraints, and `CHECK` constraints for `Priority` and `Ticket_Status`. See [docs/ER_Diagram.md](docs/ER_Diagram.md).

---

## 6. How to Run

### A. Python & Jupyter Notebook
```bash
pip install -r requirements.txt
python generate_dataset.py
jupyter notebook notebooks/IT_Helpdesk_Analysis.ipynb
```
Run all cells to reproduce `data/processed/helpdesk_cleaned.csv`, `reports/data_quality_report.csv`, `reports/analysis_summary.txt`, and all 7 visualisations.

### B. Oracle SQL
Execute the scripts in order using SQL*Plus or Oracle SQL Developer:
1. `@sql/01_create_tables.sql`
2. `@sql/02_insert_sample_data.sql`
3. `@sql/03_sla_analysis.sql`
4. `@sql/04_ticket_analysis.sql`
5. `@sql/05_create_views.sql`

### C. Power BI Dashboard
Follow [powerbi/dashboard_instructions.md](powerbi/dashboard_instructions.md) and copy the DAX measures from [powerbi/dashboard_measures.dax](powerbi/dashboard_measures.dax) to build `IT_Helpdesk_Dashboard.pbix`.

### D. Streamlit Dashboard
After installing the requirements, start the interactive dashboard with:
```bash
python -m streamlit run app.py
```

### Project deliverables
- [Live GitHub Pages dashboard](https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/)
- [Walkthrough video of the same GitHub Pages dashboard](reports/helpdesk_dashboard_demo.webm)
- [Project report (PDF)](reports/IT_Helpdesk_Project_Report.pdf)
- [Project report (Markdown)](reports/IT_Helpdesk_Project_Report.md)

---

## 7. Key Results & Insights
- **Total Clean Tickets:** 990 (825 Resolved/Closed, 165 Open/In Progress)
- **Average Resolution Time:** 8.86 hours
- **SLA Breach Rate:** 23.03% (190 of 825 resolved/closed tickets)
- **Highest Breach Priority:** Critical (34.33% breached; avg 2.09 hrs vs 2 hr SLA)
- **Top Category:** Software (230 tickets)
- **Top Department:** Operations (215 tickets)
- **Reopened Tickets:** 88 (8.89%)
- **Weekend-Created Tickets:** 267 (26.97%)

---

## 8. Limitations & Future Improvements
- **Limitations:** Uses synthetic data rather than live enterprise ITSM exports; SLA is measured in calendar hours rather than shift-based business hours; `.pbix` file must be assembled interactively in Power BI Desktop.
- **Future Improvements:** Integrate live Jira/ServiceNow APIs, add business-hour SLA calendars, and automate scheduled SQL/Power BI refreshes.

# IT Help-Desk Ticket Analysis and SLA Dashboard

**Data Analytics Project Report | Akash Yadav | 15 December 2026**

## Project overview

This project analyzes a six-month synthetic IT help-desk export using Python, Oracle SQL, Power BI specifications, a static GitHub Pages dashboard and a local Streamlit app. It separates raw and cleaned data, documents data-quality decisions, and reports ticket volume, resolution time, SLA performance and reopen activity.

| Project detail | Description |
|---|---|
| Student | Akash Yadav |
| Roll No. | 2500320100126 |
| Programme | B.Tech CSE, 2nd Year (Data Analytics) |
| Course / role | Data Analyst |
| Analysis period | June-November 2026 |
| Source / clean records | 1,015 raw / 990 validated tickets |
| SLA measure | Calendar hours |
| PDF generation | ReportLab |

> The dataset is synthetic. Results are descriptive and should not be read as live enterprise performance or forecasts.

## Contents

1. [Problem statement and objectives](#1-problem-statement-and-objectives)
2. [Project summary and workflow](#2-project-summary-and-workflow)
3. [Requirements summary](#3-requirements-summary)
4. [Dataset, CSV sample and data dictionary](#4-dataset-csv-sample-and-data-dictionary)
5. [Data quality issues and cleaning log](#5-data-quality-issues-and-cleaning-log)
6. [Data model: single-table schema](#6-data-model-single-table-schema)
7. [SQL analysis results](#7-sql-analysis-results)
8. [KPIs and charts](#8-kpis-and-charts)
9. [Dashboard pages and interactions](#9-dashboard-pages-and-interactions)
10. [Insights and interpretation](#10-insights-and-interpretation)
11. [Targets, limitations and future work](#11-targets-limitations-and-future-work)
12. [Links and repository structure](#12-links-and-repository-structure)

## 1. Problem statement and objectives

Support teams need a reliable view of ticket demand, resolution time, SLA compliance and rework. Duplicate records, missing values and invalid timestamps can make operational reports misleading.

This project cleans a synthetic help-desk export and produces consistent descriptive summaries to answer:

- How does ticket volume vary by month, priority, category and department?
- What share of resolved and closed tickets breach their SLA?
- How does resolution time vary by priority?
- How many tickets remain unresolved or are reopened?
- Which data-quality issues require correction or explicit handling?

| ID | Objective | Measure of completion |
|---|---|---|
| O1 | Inspect and preserve source fields | 1,015 raw rows and 19 documented fields |
| O2 | Produce a separate cleaned copy | 990 validated ticket rows |
| O3 | Describe operational patterns | Reconciled KPIs, summaries and charts |
| O4 | Provide SQL analysis | Oracle schema, views and query scripts |
| O5 | Present interactive results | GitHub Pages dashboard and local Streamlit app |

## 2. Project summary and workflow

| Stage | Activity | Output |
|---|---|---|
| Inspect | Review source fields, missing values, duplicates and date order | Source profile |
| Clean | Remove duplicate IDs and invalid rows; retain missing dates | Cleaned CSV and quality log |
| Derive | Calculate resolution time, open age, SLA, weekend and reopen fields | Analysis-ready dataset |
| Analyze | Group by status, month, priority, category and department | KPIs and charts |
| Query | Define Oracle tables, views and operational queries | SQL scripts |
| Present | Publish dashboards and report results | GitHub Pages, Streamlit and PDF |

Counts in this report are reproduced from the cleaned CSV using the KPI definitions and SQL logic in the repository. The PDF generator does not connect to a live Oracle database.

## 3. Requirements summary

| ID | Requirement | Evidence / status |
|---|---|---|
| FR1 | Load and profile the source CSV | Implemented in the analysis notebook |
| FR2 | Document cleaning and preserve the source | Raw CSV, processed CSV and quality log |
| FR3 | Calculate descriptive KPIs and charts | Implemented in analysis outputs |
| FR4 | Provide relational SQL and analysis queries | Oracle DDL, views and SQL scripts |
| FR5 | Provide Power BI measures and build instructions | DAX file and dashboard guide |
| FR6 | Provide interactive browser reporting | GitHub Pages and Streamlit dashboards |
| FR7 | State synthetic-data and SLA limitations | KPI definitions and project reports |

## 4. Dataset, CSV sample and data dictionary

The raw export contains 1,015 rows and 19 fields. The sample below shows selected raw fields; `NULL` means the source value is missing.

| Ticket_ID | Department | Category | Priority | Status | Created_Date | Resolution_Hours |
|---|---|---|---|---|---|---:|
| TKT-1753 | Operations | Hardware | Low | Closed | 2026-10-22 12:29 | 16.05 |
| TKT-1520 | Sales | Software | Medium | Resolved | 2026-07-06 01:39 | 2.41 |
| TKT-1211 | IT | Hardware | Critical | Resolved | 2026-08-08 18:47 | 1.41 |

| Field | Meaning |
|---|---|
| Ticket_ID | Unique ticket identifier |
| Employee_ID | Submitting employee identifier |
| Employee_Name | Submitting employee name |
| Department | Employee department |
| Ticket_Category | High-level issue category |
| Ticket_Subcategory | Specific issue type |
| Priority | Critical, High, Medium or Low |
| Ticket_Status | Open, In Progress, Resolved or Closed |
| Created_Date | Ticket creation timestamp |
| First_Response_Date | First response timestamp, when available |
| Resolved_Date | Resolution timestamp, when available |
| Closed_Date | Closure timestamp, when available |
| Assigned_Team | Responsible support team |
| Assigned_Agent | Assigned support agent, when available |
| Reopened_Count | Number of reopen events |
| SLA_Hours | Priority-based calendar-hour target |
| Resolution_Hours | Calendar hours from creation to resolution |
| SLA_Status | Met or Breached for resolved tickets |
| Feedback_Rating | Employee feedback score, when supplied |

## 5. Data quality issues and cleaning log

The quality log contains 46 issue records across seven issue types. Issue rows may refer to the same ticket.

| Issue type | Rows | Treatment |
|---|---:|---|
| Duplicate Ticket_ID | 15 | Remove duplicate row; retain first record |
| Missing Closed_Date | 10 | Retain NULL; do not fabricate a date |
| Missing Department | 6 | Label as `Unknown` |
| Missing Assigned_Agent | 5 | Label as `Unassigned` |
| Invalid Priority/Status | 4 | Exclude invalid record |
| Invalid Created_Date | 3 | Exclude invalid record |
| Invalid Date Sequence | 3 | Exclude invalid record |

**Reconciliation:** 1,015 raw rows - 15 duplicate rows - 10 invalid rows = 990 cleaned tickets. The full ticket-level log is in [data_quality_report.csv](data_quality_report.csv).

## 6. Data model: single-table schema

The cleaned analytical CSV is a flat table with one row per validated `Ticket_ID`. It contains the 19 source fields plus six derived fields. Oracle scripts separately normalize data for relational storage.

| Field | Type | Definition |
|---|---|---|
| Ticket_ID | Text | Ticket identifier |
| Employee_ID | Text | Employee identifier |
| Employee_Name | Text | Employee name |
| Department | Text | Department; missing values use `Unknown` |
| Ticket_Category | Text | High-level issue category |
| Ticket_Subcategory | Text | Specific issue type |
| Priority | Text | Critical, High, Medium or Low |
| Ticket_Status | Text | Open, In Progress, Resolved or Closed |
| Created_Date | Timestamp | Ticket creation time |
| First_Response_Date | Timestamp | First response time; may be missing |
| Resolved_Date | Timestamp | Resolution time; may be missing |
| Closed_Date | Timestamp | Closure time; may be missing |
| Assigned_Team | Text | Responsible support team |
| Assigned_Agent | Text | Assigned agent; missing values use `Unassigned` |
| Reopened_Count | Integer | Number of reopen events |
| SLA_Hours | Integer | Priority-based target in calendar hours |
| Resolution_Hours | Decimal | Elapsed hours to resolution; null while unresolved |
| SLA_Status | Text | Met or Breached |
| Feedback_Rating | Decimal | Feedback score; may be missing |
| Open_Age_Hours | Decimal | Ticket age at the 2026-12-01 reference date |
| Is_Overdue | Boolean | Whether an open ticket exceeded its SLA |
| Created_Day | Text | Weekday derived from creation date |
| Is_Weekend | Boolean | Whether creation date is Saturday or Sunday |
| Is_Reopened | Boolean | True when reopen count is greater than zero |
| Created_Month | YYYY-MM | Month derived from creation date |

## 7. SQL analysis results

The Oracle scripts cover ticket counts, grouped volume, resolution times, SLA compliance, overdue backlog, reopens and weekend demand. The results below are cross-checked against the cleaned CSV.

| Measure | Result |
|---|---:|
| Validated tickets | 990 |
| Closed | 591 |
| Resolved | 234 |
| In Progress | 97 |
| Open | 68 |
| Resolved or closed | 825 |
| Overdue open / in-progress tickets at 2026-12-01 | 165 |
| Reopened tickets / reopen events | 88 / 118 |
| Weekend-created tickets | 267 |

### Ticket volume by priority

| Priority | Tickets | Share |
|---|---:|---:|
| Critical | 75 | 7.58% |
| High | 257 | 25.96% |
| Medium | 409 | 41.31% |
| Low | 249 | 25.15% |

### Monthly ticket volume

| Month | Tickets |
|---|---:|
| 2026-06 | 149 |
| 2026-07 | 192 |
| 2026-08 | 155 |
| 2026-09 | 169 |
| 2026-10 | 178 |
| 2026-11 | 147 |

### SLA performance by priority

| Priority | Target | Resolved / closed | Met | Breached | Breach rate | Average hours |
|---|---:|---:|---:|---:|---:|---:|
| Critical | 2 h | 67 | 44 | 23 | 34.33% | 2.09 |
| High | 4 h | 210 | 153 | 57 | 27.14% | 3.66 |
| Medium | 8 h | 333 | 258 | 75 | 22.52% | 6.94 |
| Low | 24 h | 215 | 180 | 35 | 16.28% | 19.04 |

## 8. KPIs and charts

| KPI | Result |
|---|---:|
| Clean tickets | 990 |
| Resolved or closed | 825 |
| Open or in progress | 165 |
| Average resolution time | 8.86 hours |
| SLA met | 635 |
| SLA breached | 190 |
| SLA breach rate | 23.03% |
| Reopened tickets | 88 (8.89%) |
| Weekend-created tickets | 267 (26.97%) |

SLA breach rate is calculated as breached divided by resolved/closed tickets. Resolution averages exclude unresolved tickets.

### Portfolio

![Tickets by priority](charts/01_tickets_by_priority.png)

![Tickets by category](charts/02_tickets_by_category.png)

### SLA and trends

![Monthly ticket trend](charts/03_monthly_ticket_trend.png)

![SLA met versus breached](charts/04_sla_met_vs_breached.png)

![Average resolution time by priority](charts/06_avg_resolution_by_priority.png)

### Operations

![Tickets by department](charts/05_department_tickets.png)

![Ticket status distribution](charts/07_ticket_status_distribution.png)

![Reopened tickets by category](charts/08_reopened_tickets_by_category.png)

## 9. Dashboard pages and interactions

The public [GitHub Pages dashboard](https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/) is a static HTML view with six KPI cards, month/priority/department/category/status slicers, a reset button and eight charts. Selecting November returns 147 tickets; resetting returns the full 990-ticket dataset.

The local Streamlit dashboard (`app.py`) presents the same processed data in three tabs:

| Tab | Contents |
|---|---|
| Portfolio overview | KPI cards and priority/category summaries |
| SLA and trends | Monthly ticket volume, SLA status and average resolution by priority |
| Ticket operations | Department, status and reopened-ticket analysis |

The [20.1-second walkthrough](helpdesk_dashboard_demo.webm) records the public GitHub Pages interface.

## 10. Insights and interpretation

- Software is the largest category (230 tickets); Operations is the largest department (215).
- Medium priority is the largest priority group (409 tickets).
- Critical tickets have the highest SLA breach rate (34.33%).
- Low-priority tickets have the longest average resolution time (19.04 hours), against a 24-hour target.
- 88 tickets were reopened, accounting for 118 reopen events.
- Weekend demand is 26.97% of the dataset.

These are descriptive findings from synthetic data, not causal conclusions or production forecasts.

## 11. Targets, limitations and future work

### SLA targets

| Priority | Target |
|---|---:|
| Critical | 2 calendar hours |
| High | 4 calendar hours |
| Medium | 8 calendar hours |
| Low | 24 calendar hours |

### Limitations

- The dataset is synthetic, not a verified enterprise export.
- SLA time uses calendar hours rather than business-hour schedules.
- The report is descriptive and does not provide predictive risk scores.
- SQL scripts are supplied; results here are cross-checked from the cleaned CSV.

### Future work

Integrate a verified Jira or ServiceNow export, apply business-hour SLA calendars, validate fields and timestamp order at ingestion, and schedule refreshes for SQL and dashboard outputs.

## 12. Links and repository structure

| Resource | Location |
|---|---|
| GitHub repository | [Akashyadav-96/IT_Helpdesk_Ticket_Analysis](https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis) |
| Live dashboard | [GitHub Pages](https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/) |
| Walkthrough video | [GitHub Pages dashboard video](https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/blob/main/reports/helpdesk_dashboard_demo.webm) |
| PDF report | [IT_Helpdesk_Project_Report.pdf](IT_Helpdesk_Project_Report.pdf) |
| Report builder | [build_project_report.py](../build_project_report.py) |

```text
app.py                  Local Streamlit dashboard
data/raw/               Original ticket export
data/processed/         Validated analytical dataset
notebooks/              Analysis and cleaning notebook
sql/                    Oracle schema, views and queries
powerbi/                DAX measures and dashboard guidance
deploy/                 GitHub Pages dashboard
reports/charts/         Eight report figures
reports/                Quality log, summaries, reports and video
docs/                   Problem statement, KPIs and ER diagram
```

Rebuild the PDF from the repository root with `python build_project_report.py`.

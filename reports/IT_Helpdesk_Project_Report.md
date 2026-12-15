# IT HELPDESK ANALYTICS
## IT Help-Desk Ticket Analysis and SLA Dashboard

**Data Analytics Project Report | Academic Mini-Project**

| Project detail | Description |
|---|---|
| Project | IT Help-Desk Ticket Analysis |
| Student | Akash Yadav |
| Roll No. | 2500320100126 |
| Programme | B.Tech CSE, 2nd Year (Data Analytics) |
| Course | Data Analyst |
| Project role | Data Analyst |
| Domain | Operations, IT and Supply Chain |
| Tools | Python, Pandas, NumPy, Matplotlib, Seaborn, Oracle SQL, Power BI, Streamlit |
| Dataset | Synthetic IT help-desk ticket export |
| Analysis period | June 2026-November 2026 |
| Clean dataset | `data/processed/helpdesk_cleaned.csv` |
| Report date | 15 December 2026 |
| Dashboard walkthrough | [Watch the same GitHub Pages dashboard (20.1-second video)](helpdesk_dashboard_demo.webm) |
| GitHub | https://github.com/Akashyadav-96/IT_Helpdesk_Ticket_Analysis/tree/main |
| Live demo (deploy link) | https://akashyadav-96.github.io/IT_Helpdesk_Ticket_Analysis/ |

> The dataset is synthetic and is not presented as verified enterprise production data. Reported counts and percentages describe this supplied dataset only.

## Contents

1. Problem statement and objectives
2. Project summary and workflow
3. Requirements summary
4. Dataset and data quality
5. Data model
6. KPI and SQL results
7. Dashboard pages and interactions
8. Insights and interpretation
9. Recommendations
10. Limitations and future work

## 1. Problem statement and objectives

Organizations depend on responsive IT support to minimize downtime across operations, supply chain, sales, finance, HR and IT. The project examines ticket volume, resolution time, SLA compliance, reopening behavior and unresolved backlog.

| ID | Objective | Measure of completion |
|---|---|---|
| O1 | Inspect the ticket export and preserve source fields | 1,015 source records; 19 documented fields |
| O2 | Produce a separate cleaned analytical copy | 990 validated records |
| O3 | Describe ticket patterns by priority, category and department | EDA charts and reconciliation tables |
| O4 | Store the data and run analytical SQL | Oracle tables and analytical views |
| O5 | Build interactive reporting | Streamlit dashboard and Power BI specifications |

### Business questions

- How are ticket volumes distributed across priority, category and department?
- What proportion of resolved and closed tickets breach SLA targets?
- How does average resolution time differ by priority?
- Which categories generate the most reopened tickets?
- How can findings be reconciled across Python, SQL and reporting tools?

## 2. Project summary and workflow

| Stage | Activity |
|---|---|
| 1. Inspect | Load 1,015 raw records and inspect types and missing values |
| 2. Clean | Remove duplicate or invalid records; retain null values rather than fabricating data |
| 3. Analyze | Calculate KPIs and priority, category, department and monthly summaries |
| 4. Store | Create Oracle dimensions and fact tables |
| 5. Present | Publish Streamlit and Power BI reporting outputs |
| 6. Reconcile | Compare core counts and SLA calculations across tools |

## 3. Requirements summary

| ID | Requirement | Status |
|---|---|---|
| FR1 | Load and inspect the source CSV | Implemented |
| FR2 | Record cleaning decisions and preserve source data | Implemented |
| FR3 | Produce descriptive charts and executive KPIs | Implemented |
| FR4 | Create Oracle SQL tables, views and analytical queries | Implemented |
| FR5 | Provide Power BI DAX measures and dashboard instructions | Implemented |
| FR6 | Provide an interactive browser dashboard | Implemented |
| FR7 | Clearly state synthetic-data and SLA limitations | Implemented |

## 4. Dataset and data quality

The raw dataset contains 1,015 ticket records across 19 columns. Cleaning produced 990 analytical records.

| Check | Result |
|---|---|
| Raw records | 1,015 |
| Duplicate Ticket_ID rows removed | 15 |
| Invalid records excluded | 10 |
| Clean records | 990 |
| Missing Department values | 6; retained as `Unknown` |
| Missing Assigned_Agent values | 5; retained as `Unassigned` |
| Closed tickets missing Closed_Date | 10; retained as null |

The cleaning process does not fabricate resolution dates or SLA values. Invalid date sequencing and unsupported status or priority values are excluded.

## 5. Data model

The Oracle schema normalizes departments, employees, support agents, tickets and ticket status history.

- `DEPARTMENTS`
- `EMPLOYEES`
- `SUPPORT_AGENTS`
- `TICKETS`
- `TICKET_STATUS_HISTORY`

Primary and foreign keys establish entity relationships. Priority and ticket status use database constraints where applicable.

## 6. KPIs and SQL results

| KPI | Value |
|---|---:|
| Clean tickets | 990 |
| Resolved or closed tickets | 825 |
| Open or in progress tickets | 165 |
| Average resolution time | 8.86 hours |
| SLA met count | 635 |
| SLA breached count | 190 |
| SLA breach rate | 23.03% |
| Reopened tickets | 88 |
| Weekend-created tickets | 267 |

### SLA performance by priority

| Priority | SLA target | Resolved or closed | Breached | Breach rate | Average resolution |
|---|---:|---:|---:|---:|---:|
| Critical | 2 hours | 67 | 23 | 34.33% | 2.09 hours |
| High | 4 hours | 210 | 57 | 27.14% | 3.66 hours |
| Medium | 8 hours | 333 | 75 | 22.52% | 6.94 hours |
| Low | 24 hours | 215 | 35 | 16.28% | 19.04 hours |

### Distribution findings

- Software is the largest category with 230 tickets.
- Operations is the largest department with 215 tickets.
- Medium priority is the largest priority group with 409 tickets.
- 88 tickets are marked as reopened.
- 267 tickets are created on weekends.

## 7. Dashboard pages and interactions

The Streamlit dashboard provides three peer views:

| Page | Contents |
|---|---|
| Portfolio overview | Executive KPIs, priority and category summaries |
| SLA and trends | Monthly volume, SLA status and resolution time |
| Ticket operations | Department, status and reopened-ticket analysis |

Global sidebar filters apply month, priority, department, ticket category and status selections. Empty selections are not assumed to mean all records; users can restore defaults by selecting all available values.

## 8. Insights and interpretation

- Critical tickets have the highest SLA breach rate: 34.33%.
- Low-priority tickets have the longest average resolution time: 19.04 hours.
- Software support is the leading category and may benefit from stronger self-service and documentation.
- The reopen rate of 8.89% suggests a need for closure verification.
- Weekend demand represents 26.97% of all tickets.

These findings are descriptive associations in a synthetic dataset, not causal claims or production forecasts.

## 9. Recommendations

1. Add rapid escalation alerts for Critical and High tickets.
2. Expand knowledge articles and automated checks for Software issues.
3. Review weekend staffing and on-call coverage.
4. Add a closure-verification checklist to reduce reopen rates.
5. Validate required fields and timestamp ordering before the ticketing export reaches analytics.

## 10. Limitations and future work

- The dataset is synthetic rather than verified enterprise ticket data.
- SLA is measured in calendar hours rather than business hours.
- The analysis is descriptive and does not provide predictive ticket-risk scores.
- Future work should integrate live Jira or ServiceNow exports, business-hour calendars and scheduled refreshes.

# KPI Definitions & Business Rules

All KPIs below are defined identically across **Python (Pandas)**, **Oracle SQL**, and **Power BI (DAX)** to ensure a single source of truth.

---

## 1. SLA Target Rules (Calendar Hours)
| Priority | SLA Target (Hours) |
| :--- | :--- |
| **Critical** | 2 hours |
| **High** | 4 hours |
| **Medium** | 8 hours |
| **Low** | 24 hours |

> **Consistency Note:** All duration calculations use **calendar hours** (`24/7` elapsed time). Weekend-created tickets are flagged separately (`Is_Weekend`) rather than silently excluded from SLA calculations.

---

## 2. Core KPI Definitions

| KPI Name | Definition & Formula | Scope |
| :--- | :--- | :--- |
| **Total Tickets** | Total count of unique, validated tickets (`COUNT(Ticket_ID)`). | All clean tickets |
| **Resolved Tickets** | Count of tickets where `Ticket_Status IN ('Resolved', 'Closed')`. | Resolved & Closed |
| **Open (Unresolved) Tickets** | Count of tickets where `Ticket_Status IN ('Open', 'In Progress')`. | Open & In Progress |
| **Resolution Hours** | `(Resolved_Date - Created_Date)` in calendar hours, rounded to 2 decimal places. Never fabricated for unresolved tickets (`NULL`/`NaN`). | Resolved & Closed |
| **Average Resolution Hours** | `AVG(Resolution_Hours)` across resolved and closed tickets. | Resolved & Closed |
| **SLA Met Count** | Count of resolved/closed tickets where `Resolution_Hours <= SLA_Hours`. | Resolved & Closed |
| **SLA Breached Count** | Count of resolved/closed tickets where `Resolution_Hours > SLA_Hours`. | Resolved & Closed |
| **SLA Breach Percentage** | `(SLA Breached Count / Resolved Tickets) * 100`. | Resolved & Closed |
| **Reopened Tickets** | Count of tickets where `Reopened_Count > 0`. | All clean tickets |
| **Reopened Ticket Percentage** | `(Reopened Tickets / Total Tickets) * 100`. | All clean tickets |
| **Weekend-Created Tickets** | Count of tickets where `Created_Date` falls on Saturday or Sunday. | All clean tickets |
| **Open Age Hours** | `(Analysis_Date - Created_Date)` in calendar hours for unresolved tickets (`Analysis_Date = 2026-12-01 00:00:00`). | Open & In Progress |
| **Overdue Open Tickets** | Count of unresolved tickets where `Open_Age_Hours > SLA_Hours`. | Open & In Progress |

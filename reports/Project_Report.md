# IT Help-Desk Ticket Analysis — Business Insights & Project Report

**Domain:** Operations, IT and Supply Chain  
**Analysis Period:** June 2026 – November 2026 (Evaluation Reference Date: `2026-12-01`)  
**Dataset:** `data/processed/helpdesk_cleaned.csv` (990 validated tickets from 1,015 raw records)

---

## 1. Executive Summary & Key Metrics

| Metric | Observed Value |
| :--- | :--- |
| **Raw Records Loaded** | 1,015 |
| **Duplicates Removed** | 15 |
| **Invalid Records Excluded** | 10 (3 invalid `Created_Date`, 3 `Resolved_Date < Created_Date`, 4 invalid Priority/Status) |
| **Total Clean Tickets Analysed** | **990** |
| **Resolved / Closed Tickets** | **825** (83.33%) |
| **Unresolved Tickets (Open / In Progress)** | **165** (16.67% — all 165 overdue as of `2026-12-01`) |
| **Average Resolution Time** | **8.86 hours** |
| **SLA Met Count** | **635** (76.97% of resolved/closed) |
| **SLA Breached Count** | **190** (**23.03%** of resolved/closed) |
| **Reopened Tickets** | **88** (**8.89%** of clean tickets) |
| **Weekend-Created Tickets** | **267** (**26.97%** of clean tickets) |
| **Closed Tickets Missing `Closed_Date`** | **10** (retained as null; not fabricated) |

---

## 2. Detailed Findings

### 2.1 Ticket Volume & Category Distribution
- **Most Common Category:** **Software** generated the highest volume with **230 tickets** (23.23%), followed by Hardware, Network, Access Management, Email, Printer, and Other.
- **Most Common Priority:** **Medium** priority accounted for the largest share with **409 tickets** (41.31%).
- **Department with Maximum Tickets:** **Operations** logged the most support requests (**215 tickets**, 21.72%), reflecting high operational dependency on IT systems.

### 2.2 Resolution Time & SLA Performance by Priority
| Priority | SLA Target | Resolved/Closed | Breached Count | SLA Breach % | Avg Resolution Time |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Critical** | 2 hrs | 67 | 23 | **34.33%** | 2.09 hrs |
| **High** | 4 hrs | 210 | 57 | **27.14%** | 3.66 hrs |
| **Medium** | 8 hrs | 333 | 75 | **22.52%** | 6.94 hrs |
| **Low** | 24 hrs | 215 | 35 | **16.28%** | **19.04 hrs** |

- **Highest Average Resolution Time:** **Low** priority tickets took the longest on average (**19.04 hours**), which is expected given their 24-hour SLA window.
- **Highest SLA Breach Rate:** **Critical** tickets experienced the highest SLA breach rate (**34.33%**, 23 of 67), with an average resolution time of **2.09 hours**—slightly above the 2-hour SLA target. **High** priority tickets also had a notable **27.14%** breach rate.

### 2.3 Reopened & Weekend Tickets
- **Reopened Tickets:** **88 tickets (8.89%)** were reopened at least once, signaling potential gaps in first-contact resolution or verification before closing tickets.
- **Weekend Demand:** **267 tickets (26.97%)** were created on Saturdays or Sundays. Under a 24/7 calendar-hour SLA model, weekend tickets contribute directly to SLA pressure if weekend staffing is limited.

### 2.4 Data Quality Validation Summary
- **46 total data-quality issues** were logged in `reports/data_quality_report.csv`:
  - 15 duplicate `Ticket_ID` rows removed (first occurrence retained).
  - 10 invalid records excluded (3 unparseable `Created_Date`, 3 negative resolution durations where `Resolved_Date < Created_Date`, 4 invalid `Priority` or `Ticket_Status` values).
  - 6 missing `Department` values imputed as `'Unknown'` and 5 missing `Assigned_Agent` values imputed as `'Unassigned'`.
  - 10 `Closed` tickets with missing `Closed_Date` retained with null `Closed_Date` (never fabricated).
- **20-Ticket Manual Audit:** 20 randomly sampled resolved/closed tickets were verified programmatically against their raw `Created_Date` and `Resolved_Date` timestamps; all 20 matched both `Resolution_Hours` and `SLA_Status` with 100% accuracy.

---

## 3. Actionable Recommendations
1. **Dedicated Rapid-Response Queue for Critical & High Tickets:** Since Critical tickets breach SLA 34.33% of the time (avg 2.09h vs 2.00h target), implement automated escalation alerts at 60 minutes for Critical tickets and 120 minutes for High tickets.
2. **Self-Service & Knowledge Base for Software Issues:** Because Software is the top category (230 tickets), deploy self-service troubleshooting guides and automated license/update checks to deflect repetitive Tier-1 tickets.
3. **Weekend On-Call Coverage:** With 26.97% of tickets arriving on weekends, introduce a rotating weekend shift or automated triage for Critical/High weekend incidents.
4. **Closure Verification Checklist:** To reduce the 8.89% reopen rate, require agents to confirm user sign-off before marking tickets `Resolved`/`Closed`.
5. **Enforce Ticket Form Validation:** Add mandatory field validation for `Department`, `Assigned_Agent`, `Closed_Date`, and timestamp ordering in the ticketing system to prevent the 46 data-quality anomalies observed in raw exports.

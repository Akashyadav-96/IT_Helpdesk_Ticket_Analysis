# Problem Statement: IT Help-Desk Ticket Analysis

## 1. Background
Modern organizations rely heavily on internal IT infrastructure, enterprise software, networks, and hardware to keep daily operations running smoothly across departments such as Operations, Supply Chain, Sales, Finance, and Human Resources. When employees encounter technical issues, they submit support requests through an IT Help-Desk ticketing system.

## 2. Business Problem
Without structured monitoring and analytics, IT support teams struggle to answer critical operational questions:
- **Workload Visibility:** How many IT support tickets are received each month, and which departments or categories generate the most complaints?
- **Resolution Efficiency:** How long does it take to resolve tickets across different priority levels?
- **SLA Compliance:** What percentage of tickets violate their Service Level Agreement (SLA) deadlines, and where are the bottlenecks?
- **Quality & Rework:** How many tickets are reopened after initial resolution, indicating incomplete fixes?
- **Backlog & Off-Hours Demand:** How many tickets remain unresolved or overdue, and what proportion of tickets arrive on weekends?
- **Data Reliability:** Raw ticket exports often contain duplicate records, invalid timestamps, missing fields, and inconsistent status values that distort management reporting.

## 3. Project Objective
This project builds an end-to-end **IT Help-Desk Ticket Analysis** pipeline using **Python**, **Oracle SQL**, and **Microsoft Power BI** to:
1. Clean and validate raw help-desk ticket data while documenting all data-quality issues.
2. Standardize resolution time and SLA compliance calculations across Python, SQL, and Power BI.
3. Design a normalized Oracle SQL relational schema and analytical views for structured querying.
4. Deliver an interactive Power BI dashboard design and actionable business recommendations to improve IT support efficiency.

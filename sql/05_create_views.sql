-- ============================================================================
-- File: 05_create_views.sql
-- Project: IT Help-Desk Ticket Analysis
-- Description: Creates analytical Oracle SQL views for Power BI reporting.
-- ============================================================================

-- 1. Master Ticket Analytics View (joins dimensions and computes flags/metrics)
CREATE OR REPLACE VIEW VW_HELPDESK_TICKET_ANALYTICS AS
SELECT
    t.ticket_id,
    t.employee_id,
    e.employee_name,
    d.department_name AS department,
    t.ticket_category,
    t.ticket_subcategory,
    t.priority,
    t.ticket_status,
    t.created_date,
    TO_CHAR(t.created_date, 'YYYY-MM') AS created_month,
    TO_CHAR(t.created_date, 'DAY', 'NLS_DATE_LANGUAGE=ENGLISH') AS created_day,
    CASE
        WHEN TO_CHAR(t.created_date, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN')
        THEN 'Y' ELSE 'N'
    END AS is_weekend,
    t.first_response_date,
    t.resolved_date,
    t.closed_date,
    sa.assigned_team,
    sa.agent_name AS assigned_agent,
    t.reopened_count,
    CASE WHEN t.reopened_count > 0 THEN 'Y' ELSE 'N' END AS is_reopened,
    t.sla_hours,
    CASE
        WHEN t.ticket_status IN ('Resolved', 'Closed') AND t.resolved_date IS NOT NULL
        THEN ROUND((CAST(t.resolved_date AS DATE) - CAST(t.created_date AS DATE)) * 24, 2)
        ELSE NULL
    END AS resolution_hours,
    CASE
        WHEN t.ticket_status IN ('Resolved', 'Closed') AND t.resolved_date IS NOT NULL THEN
            CASE
                WHEN ((CAST(t.resolved_date AS DATE) - CAST(t.created_date AS DATE)) * 24) > t.sla_hours
                THEN 'Breached' ELSE 'Met'
            END
        ELSE 'Pending'
    END AS sla_status,
    t.feedback_rating
FROM TICKETS t
JOIN EMPLOYEES e ON t.employee_id = e.employee_id
JOIN DEPARTMENTS d ON e.department_id = d.department_id
LEFT JOIN SUPPORT_AGENTS sa ON t.agent_id = sa.agent_id;

-- 2. SLA Summary View by Priority
CREATE OR REPLACE VIEW VW_SLA_SUMMARY_BY_PRIORITY AS
SELECT
    priority,
    sla_hours,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN ticket_status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN sla_status = 'Met' THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN sla_status = 'Breached' THEN 1 ELSE 0 END) AS sla_breached_count,
    ROUND(
        SUM(CASE WHEN sla_status = 'Breached' THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN ticket_status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_breach_pct,
    ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
FROM VW_HELPDESK_TICKET_ANALYTICS
GROUP BY priority, sla_hours;

-- 3. Department and Category Summary View
CREATE OR REPLACE VIEW VW_DEPARTMENT_TICKET_SUMMARY AS
SELECT
    department,
    ticket_category,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN ticket_status IN ('Open', 'In Progress') THEN 1 ELSE 0 END) AS open_tickets,
    SUM(CASE WHEN is_reopened = 'Y' THEN 1 ELSE 0 END) AS reopened_tickets,
    ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
FROM VW_HELPDESK_TICKET_ANALYTICS
GROUP BY department, ticket_category;

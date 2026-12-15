-- ============================================================================
-- File: 03_sla_analysis.sql
-- Project: IT Help-Desk Ticket Analysis
-- Description: Oracle SQL queries for SLA compliance, resolution time,
--              overdue unresolved tickets, and SLA breach percentages.
-- ============================================================================

-- 4. Average Resolution Time (Overall and by Priority) - Calendar Hours
SELECT
    ROUND(AVG((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24), 2) AS avg_resolution_hours
FROM TICKETS
WHERE ticket_status IN ('Resolved', 'Closed')
  AND resolved_date IS NOT NULL;

SELECT
    priority,
    sla_hours,
    COUNT(*) AS resolved_ticket_count,
    ROUND(AVG((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24), 2) AS avg_resolution_hours
FROM TICKETS
WHERE ticket_status IN ('Resolved', 'Closed')
  AND resolved_date IS NOT NULL
GROUP BY priority, sla_hours
ORDER BY sla_hours;

-- 5. SLA Breached Tickets (Detailed List)
SELECT
    t.ticket_id,
    e.employee_name,
    d.department_name,
    t.ticket_category,
    t.priority,
    t.sla_hours,
    ROUND((CAST(t.resolved_date AS DATE) - CAST(t.created_date AS DATE)) * 24, 2) AS calc_resolution_hours,
    ROUND(((CAST(t.resolved_date AS DATE) - CAST(t.created_date AS DATE)) * 24) - t.sla_hours, 2) AS breach_by_hours
FROM TICKETS t
JOIN EMPLOYEES e ON t.employee_id = e.employee_id
JOIN DEPARTMENTS d ON e.department_id = d.department_id
WHERE t.ticket_status IN ('Resolved', 'Closed')
  AND t.resolved_date IS NOT NULL
  AND ((CAST(t.resolved_date AS DATE) - CAST(t.created_date AS DATE)) * 24) > t.sla_hours
ORDER BY breach_by_hours DESC;

-- 6. SLA Breach Percentage (Overall and by Priority)
SELECT
    COUNT(*) AS total_resolved_tickets,
    SUM(CASE
        WHEN ((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24) > sla_hours THEN 1
        ELSE 0
    END) AS sla_breached_count,
    SUM(CASE
        WHEN ((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24) <= sla_hours THEN 1
        ELSE 0
    END) AS sla_met_count,
    ROUND(
        SUM(CASE
            WHEN ((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24) > sla_hours THEN 1
            ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS sla_breach_percentage
FROM TICKETS
WHERE ticket_status IN ('Resolved', 'Closed')
  AND resolved_date IS NOT NULL;

SELECT
    priority,
    COUNT(*) AS resolved_tickets,
    SUM(CASE
        WHEN ((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24) > sla_hours THEN 1
        ELSE 0
    END) AS sla_breached_count,
    ROUND(
        SUM(CASE
            WHEN ((CAST(resolved_date AS DATE) - CAST(created_date AS DATE)) * 24) > sla_hours THEN 1
            ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS sla_breach_percentage
FROM TICKETS
WHERE ticket_status IN ('Resolved', 'Closed')
  AND resolved_date IS NOT NULL
GROUP BY priority
ORDER BY sla_breach_percentage DESC;

-- Overdue Unresolved Tickets (evaluated against configurable analysis date 2026-12-01)
SELECT
    ticket_id,
    priority,
    ticket_status,
    created_date,
    sla_hours,
    ROUND((TO_DATE('2026-12-01 00:00:00', 'YYYY-MM-DD HH24:MI:SS') - CAST(created_date AS DATE)) * 24, 2) AS open_age_hours,
    CASE
        WHEN ((TO_DATE('2026-12-01 00:00:00', 'YYYY-MM-DD HH24:MI:SS') - CAST(created_date AS DATE)) * 24) > sla_hours
        THEN 'Overdue'
        ELSE 'Within SLA'
    END AS overdue_status
FROM TICKETS
WHERE ticket_status IN ('Open', 'In Progress')
ORDER BY open_age_hours DESC;

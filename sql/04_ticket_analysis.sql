-- ============================================================================
-- File: 04_ticket_analysis.sql
-- Project: IT Help-Desk Ticket Analysis
-- Description: Core operational and trend queries for IT help-desk tickets.
-- ============================================================================

-- 1. Total Number of Tickets
SELECT COUNT(*) AS total_tickets
FROM TICKETS;

-- 2. Tickets Grouped by Priority
SELECT
    priority,
    COUNT(*) AS ticket_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM TICKETS
GROUP BY priority
ORDER BY CASE priority
    WHEN 'Critical' THEN 1
    WHEN 'High' THEN 2
    WHEN 'Medium' THEN 3
    WHEN 'Low' THEN 4
END;

-- 3. Tickets Grouped by Category
SELECT
    ticket_category,
    COUNT(*) AS ticket_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM TICKETS
GROUP BY ticket_category
ORDER BY ticket_count DESC;

-- 7. Reopened Tickets (Summary and List)
SELECT
    COUNT(*) AS reopened_ticket_count,
    SUM(reopened_count) AS total_reopen_events
FROM TICKETS
WHERE reopened_count > 0;

SELECT
    ticket_id,
    ticket_category,
    priority,
    ticket_status,
    reopened_count
FROM TICKETS
WHERE reopened_count > 0
ORDER BY reopened_count DESC, ticket_id;

-- 8. Open and Unresolved Tickets
SELECT
    ticket_status,
    COUNT(*) AS unresolved_count
FROM TICKETS
WHERE ticket_status IN ('Open', 'In Progress')
GROUP BY ticket_status;

-- 9. Department-wise Ticket Count
SELECT
    d.department_name,
    COUNT(t.ticket_id) AS ticket_count
FROM DEPARTMENTS d
LEFT JOIN EMPLOYEES e ON d.department_id = e.department_id
LEFT JOIN TICKETS t ON e.employee_id = t.employee_id
GROUP BY d.department_name
ORDER BY ticket_count DESC;

-- 10. Agent-wise Resolved Ticket Count
SELECT
    sa.agent_name,
    sa.assigned_team,
    COUNT(t.ticket_id) AS resolved_ticket_count,
    ROUND(AVG(t.resolution_hours), 2) AS avg_resolution_hours
FROM SUPPORT_AGENTS sa
LEFT JOIN TICKETS t
    ON sa.agent_id = t.agent_id
   AND t.ticket_status IN ('Resolved', 'Closed')
GROUP BY sa.agent_name, sa.assigned_team
ORDER BY resolved_ticket_count DESC;

-- 11. Monthly Ticket Trend
SELECT
    TO_CHAR(created_date, 'YYYY-MM') AS ticket_month,
    COUNT(*) AS ticket_count
FROM TICKETS
GROUP BY TO_CHAR(created_date, 'YYYY-MM')
ORDER BY ticket_month;

-- 12. Weekend-Created Tickets (Saturday and Sunday)
SELECT
    TO_CHAR(created_date, 'DAY', 'NLS_DATE_LANGUAGE=ENGLISH') AS day_name,
    COUNT(*) AS weekend_ticket_count
FROM TICKETS
WHERE TO_CHAR(created_date, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN')
GROUP BY TO_CHAR(created_date, 'DAY', 'NLS_DATE_LANGUAGE=ENGLISH')
ORDER BY weekend_ticket_count DESC;

-- 13. Tickets with Missing Close Dates (Closed status but NULL closed_date)
SELECT
    ticket_id,
    ticket_category,
    priority,
    ticket_status,
    created_date,
    resolved_date,
    closed_date
FROM TICKETS
WHERE ticket_status = 'Closed'
  AND closed_date IS NULL;

-- 14. Top 5 Categories Generating the Most Tickets
SELECT
    ticket_category,
    COUNT(*) AS ticket_count
FROM TICKETS
GROUP BY ticket_category
ORDER BY ticket_count DESC
FETCH FIRST 5 ROWS ONLY;

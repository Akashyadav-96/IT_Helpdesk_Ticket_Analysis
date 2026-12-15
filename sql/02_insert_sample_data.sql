-- ============================================================================
-- File: 02_insert_sample_data.sql
-- Project: IT Help-Desk Ticket Analysis
-- Description: Inserts sample master data and representative tickets into
--              Oracle tables for testing SQL queries and views.
-- ============================================================================

-- 1. Insert Departments
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (1, 'Operations', 'Building A');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (2, 'Supply Chain', 'Logistics Hub');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (3, 'Sales', 'Building B');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (4, 'Finance', 'Building A');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (5, 'Human Resources', 'Building C');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (6, 'IT', 'Tech Center');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (7, 'Marketing', 'Building B');
INSERT INTO DEPARTMENTS (department_id, department_name, location) VALUES (8, 'Procurement', 'Logistics Hub');

-- 2. Insert Employees
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-101', 'Aditya Agarwal', 'aditya.agarwal@company.com', 1);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-102', 'Bhavna Chauhan', 'bhavna.chauhan@company.com', 2);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-103', 'Chetan Dixit', 'chetan.dixit@company.com', 3);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-104', 'Deepak Goyal', 'deepak.goyal@company.com', 4);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-105', 'Esha Hegde', 'esha.hegde@company.com', 5);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-106', 'Farhan Jain', 'farhan.jain@company.com', 6);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-107', 'Gaurav Khanna', 'gaurav.khanna@company.com', 7);
INSERT INTO EMPLOYEES (employee_id, employee_name, email, department_id) VALUES ('EMP-108', 'Ishita Mishra', 'ishita.mishra@company.com', 8);

-- 3. Insert Support Agents
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (101, 'Aarav Sharma', 'Desktop Support', 'Y');
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (102, 'Sneha Kulkarni', 'Application Support', 'Y');
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (103, 'Karthik Reddy', 'Network Operations', 'Y');
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (104, 'Neha Gupta', 'Messaging and Collaboration', 'Y');
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (105, 'Divya Kapoor', 'Identity and Access', 'Y');
INSERT INTO SUPPORT_AGENTS (agent_id, agent_name, assigned_team, is_active) VALUES (106, 'Pooja Bansal', 'Print and Facilities IT', 'Y');

-- 4. Insert Representative Sample Tickets
-- Ticket 1: Critical, Closed, SLA Met (1.5h <= 2h)
INSERT INTO TICKETS VALUES (
    'TKT-1001', 'EMP-101', 103, 'Network', 'VPN Disconnect', 'Critical', 'Closed',
    TO_TIMESTAMP('2026-06-05 09:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-06-05 09:15:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-06-05 10:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-06-05 12:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    0, 2, 1.50, 'Met', 5
);

-- Ticket 2: High, Closed, SLA Breached (5.5h > 4h), Reopened once
INSERT INTO TICKETS VALUES (
    'TKT-1002', 'EMP-102', 102, 'Software', 'ERP Error', 'High', 'Closed',
    TO_TIMESTAMP('2026-06-13 11:00:00', 'YYYY-MM-DD HH24:MI:SS'), -- Saturday (Weekend)
    TO_TIMESTAMP('2026-06-13 11:45:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-06-13 16:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-06-14 10:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    1, 4, 5.50, 'Breached', 2
);

-- Ticket 3: Medium, Resolved, SLA Met (6.0h <= 8h)
INSERT INTO TICKETS VALUES (
    'TKT-1003', 'EMP-103', 101, 'Hardware', 'Laptop Issue', 'Medium', 'Resolved',
    TO_TIMESTAMP('2026-07-08 10:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-07-08 11:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-07-08 16:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    NULL,
    0, 8, 6.00, 'Met', 4
);

-- Ticket 4: Low, Closed with missing Closed_Date, SLA Met (12.0h <= 24h)
INSERT INTO TICKETS VALUES (
    'TKT-1004', 'EMP-104', 104, 'Email', 'Outlook Sync', 'Low', 'Closed',
    TO_TIMESTAMP('2026-08-19 09:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-08-19 11:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    TO_TIMESTAMP('2026-08-19 21:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    NULL,
    0, 24, 12.00, 'Met', 5
);

-- Ticket 5: High, In Progress (Unresolved)
INSERT INTO TICKETS VALUES (
    'TKT-1005', 'EMP-105', 105, 'Access Management', 'MFA Token', 'High', 'In Progress',
    TO_TIMESTAMP('2026-11-28 14:00:00', 'YYYY-MM-DD HH24:MI:SS'), -- Saturday (Weekend)
    TO_TIMESTAMP('2026-11-28 14:30:00', 'YYYY-MM-DD HH24:MI:SS'),
    NULL, NULL,
    0, 4, NULL, 'Pending', NULL
);

-- Ticket 6: Medium, Open (Unresolved)
INSERT INTO TICKETS VALUES (
    'TKT-1006', 'EMP-106', 106, 'Printer', 'Paper Jam', 'Medium', 'Open',
    TO_TIMESTAMP('2026-11-30 16:00:00', 'YYYY-MM-DD HH24:MI:SS'),
    NULL, NULL, NULL,
    0, 8, NULL, 'Pending', NULL
);

-- 5. Insert Ticket Status History
INSERT INTO TICKET_STATUS_HISTORY VALUES (1, 'TKT-1001', NULL, 'Open', TO_TIMESTAMP('2026-06-05 09:00:00', 'YYYY-MM-DD HH24:MI:SS'), 103, 'Ticket created');
INSERT INTO TICKET_STATUS_HISTORY VALUES (2, 'TKT-1001', 'Open', 'In Progress', TO_TIMESTAMP('2026-06-05 09:15:00', 'YYYY-MM-DD HH24:MI:SS'), 103, 'Agent investigating VPN');
INSERT INTO TICKET_STATUS_HISTORY VALUES (3, 'TKT-1001', 'In Progress', 'Resolved', TO_TIMESTAMP('2026-06-05 10:30:00', 'YYYY-MM-DD HH24:MI:SS'), 103, 'VPN gateway reset');
INSERT INTO TICKET_STATUS_HISTORY VALUES (4, 'TKT-1001', 'Resolved', 'Closed', TO_TIMESTAMP('2026-06-05 12:00:00', 'YYYY-MM-DD HH24:MI:SS'), 103, 'User confirmed fix');

INSERT INTO TICKET_STATUS_HISTORY VALUES (5, 'TKT-1002', NULL, 'Open', TO_TIMESTAMP('2026-06-13 11:00:00', 'YYYY-MM-DD HH24:MI:SS'), 102, 'Ticket created on weekend');
INSERT INTO TICKET_STATUS_HISTORY VALUES (6, 'TKT-1002', 'Open', 'In Progress', TO_TIMESTAMP('2026-06-13 11:45:00', 'YYYY-MM-DD HH24:MI:SS'), 102, 'Assigned to App Support');
INSERT INTO TICKET_STATUS_HISTORY VALUES (7, 'TKT-1002', 'In Progress', 'Resolved', TO_TIMESTAMP('2026-06-13 16:30:00', 'YYYY-MM-DD HH24:MI:SS'), 102, 'ERP patch applied');

COMMIT;

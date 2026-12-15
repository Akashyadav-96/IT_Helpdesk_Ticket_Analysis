-- ============================================================================
-- File: 01_create_tables.sql
-- Project: IT Help-Desk Ticket Analysis
-- Database: Oracle Database (12c / 19c / 21c compatible)
-- Description: Creates normalized relational schema for IT help-desk tickets.
-- ============================================================================

-- Drop tables in reverse dependency order (if re-running script)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TICKET_STATUS_HISTORY CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE TICKETS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE SUPPORT_AGENTS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE EMPLOYEES CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DEPARTMENTS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

-- 1. DEPARTMENTS
CREATE TABLE DEPARTMENTS (
    department_id     NUMBER(10)     PRIMARY KEY,
    department_name   VARCHAR2(100)  NOT NULL UNIQUE,
    location          VARCHAR2(100)  DEFAULT 'Headquarters' NOT NULL
);

-- 2. EMPLOYEES
CREATE TABLE EMPLOYEES (
    employee_id       VARCHAR2(20)   PRIMARY KEY,
    employee_name     VARCHAR2(100)  NOT NULL,
    email             VARCHAR2(150)  UNIQUE,
    department_id     NUMBER(10)     NOT NULL,
    CONSTRAINT fk_emp_dept FOREIGN KEY (department_id)
        REFERENCES DEPARTMENTS (department_id)
);

-- 3. SUPPORT_AGENTS
CREATE TABLE SUPPORT_AGENTS (
    agent_id          NUMBER(10)     PRIMARY KEY,
    agent_name        VARCHAR2(100)  NOT NULL,
    assigned_team     VARCHAR2(100)  NOT NULL,
    is_active         CHAR(1)        DEFAULT 'Y' NOT NULL,
    CONSTRAINT chk_agent_active CHECK (is_active IN ('Y', 'N'))
);

-- 4. TICKETS
CREATE TABLE TICKETS (
    ticket_id           VARCHAR2(20)   PRIMARY KEY,
    employee_id         VARCHAR2(20)   NOT NULL,
    agent_id            NUMBER(10),
    ticket_category     VARCHAR2(50)   NOT NULL,
    ticket_subcategory  VARCHAR2(100)  NOT NULL,
    priority            VARCHAR2(20)   NOT NULL,
    ticket_status       VARCHAR2(20)   NOT NULL,
    created_date        TIMESTAMP      NOT NULL,
    first_response_date TIMESTAMP,
    resolved_date       TIMESTAMP,
    closed_date         TIMESTAMP,
    reopened_count      NUMBER(5)      DEFAULT 0 NOT NULL,
    sla_hours           NUMBER(5)      NOT NULL,
    resolution_hours    NUMBER(10, 2),
    sla_status          VARCHAR2(20),
    feedback_rating     NUMBER(1),
    CONSTRAINT fk_ticket_emp FOREIGN KEY (employee_id)
        REFERENCES EMPLOYEES (employee_id),
    CONSTRAINT fk_ticket_agent FOREIGN KEY (agent_id)
        REFERENCES SUPPORT_AGENTS (agent_id),
    CONSTRAINT chk_ticket_priority CHECK (priority IN ('Critical', 'High', 'Medium', 'Low')),
    CONSTRAINT chk_ticket_status CHECK (ticket_status IN ('Open', 'In Progress', 'Resolved', 'Closed')),
    CONSTRAINT chk_reopened_nonneg CHECK (reopened_count >= 0),
    CONSTRAINT chk_sla_hours_pos CHECK (sla_hours IN (2, 4, 8, 24)),
    CONSTRAINT chk_feedback_range CHECK (feedback_rating IS NULL OR feedback_rating BETWEEN 1 AND 5)
);

-- 5. TICKET_STATUS_HISTORY
CREATE TABLE TICKET_STATUS_HISTORY (
    history_id        NUMBER(12)     PRIMARY KEY,
    ticket_id         VARCHAR2(20)   NOT NULL,
    old_status        VARCHAR2(20),
    new_status        VARCHAR2(20)   NOT NULL,
    changed_date      TIMESTAMP      NOT NULL,
    changed_by_agent  NUMBER(10),
    remarks           VARCHAR2(250),
    CONSTRAINT fk_hist_ticket FOREIGN KEY (ticket_id)
        REFERENCES TICKETS (ticket_id),
    CONSTRAINT fk_hist_agent FOREIGN KEY (changed_by_agent)
        REFERENCES SUPPORT_AGENTS (agent_id),
    CONSTRAINT chk_hist_new_status CHECK (new_status IN ('Open', 'In Progress', 'Resolved', 'Closed'))
);
    
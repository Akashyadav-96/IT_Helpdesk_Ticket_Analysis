# Database Entity-Relationship (ER) Diagram

The Oracle SQL schema consists of 5 normalized tables designed to track departments, employees, support agents, help-desk tickets, and ticket status transitions.

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "has"
    EMPLOYEES ||--o{ TICKETS : "raises"
    SUPPORT_AGENTS ||--o{ TICKETS : "assigned_to"
    TICKETS ||--o{ TICKET_STATUS_HISTORY : "tracks"
    SUPPORT_AGENTS ||--o{ TICKET_STATUS_HISTORY : "updates"

    DEPARTMENTS {
        NUMBER department_id PK
        VARCHAR2 department_name UK
        VARCHAR2 location
    }

    EMPLOYEES {
        VARCHAR2 employee_id PK
        VARCHAR2 employee_name
        VARCHAR2 email UK
        NUMBER department_id FK
    }

    SUPPORT_AGENTS {
        NUMBER agent_id PK
        VARCHAR2 agent_name
        VARCHAR2 assigned_team
        CHAR is_active
    }

    TICKETS {
        VARCHAR2 ticket_id PK
        VARCHAR2 employee_id FK
        NUMBER agent_id FK
        VARCHAR2 ticket_category
        VARCHAR2 ticket_subcategory
        VARCHAR2 priority
        VARCHAR2 ticket_status
        TIMESTAMP created_date
        TIMESTAMP first_response_date
        TIMESTAMP resolved_date
        TIMESTAMP closed_date
        NUMBER reopened_count
        NUMBER sla_hours
        NUMBER resolution_hours
        VARCHAR2 sla_status
        NUMBER feedback_rating
    }

    TICKET_STATUS_HISTORY {
        NUMBER history_id PK
        VARCHAR2 ticket_id FK
        VARCHAR2 old_status
        VARCHAR2 new_status
        TIMESTAMP changed_date
        NUMBER changed_by_agent FK
        VARCHAR2 remarks
    }
```

## Table Relationships Summary
1. **DEPARTMENTS → EMPLOYEES (1:N):** Each department has many employees; each employee belongs to one department.
2. **EMPLOYEES → TICKETS (1:N):** An employee can raise multiple help-desk tickets; each ticket is raised by one employee.
3. **SUPPORT_AGENTS → TICKETS (1:N):** A support agent can be assigned multiple tickets; a ticket may be assigned to one support agent (nullable for newly opened unassigned tickets).
4. **TICKETS → TICKET_STATUS_HISTORY (1:N):** Each ticket can have multiple status transition records over its lifecycle.
5. **SUPPORT_AGENTS → TICKET_STATUS_HISTORY (1:N):** Support agents record status updates in the history table.

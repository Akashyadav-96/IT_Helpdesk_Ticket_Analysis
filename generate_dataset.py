"""
Synthetic IT Help-Desk Ticket Dataset Generator
-----------------------------------------------
Generates a reproducible synthetic dataset of ~1,000 IT help-desk tickets
spanning 6 months (2026-06-01 to 2026-11-30), including intentional data-quality
issues for cleaning and validation exercises.

Output: data/raw/helpdesk_tickets.csv
"""

import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# Fixed random seed for reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# Configuration
NUM_BASE_TICKETS = 1000
START_DATE = datetime(2026, 6, 1, 0, 0, 0)
END_DATE = datetime(2026, 11, 30, 23, 59, 0)

# Master data
DEPARTMENTS = [
    "Operations",
    "Supply Chain",
    "Sales",
    "Finance",
    "Human Resources",
    "IT",
    "Marketing",
    "Procurement",
]
DEPT_WEIGHTS = [0.22, 0.18, 0.15, 0.12, 0.10, 0.08, 0.08, 0.07]

CATEGORIES = {
    "Hardware": ["Laptop Issue", "Monitor Flickering", "Keyboard/Mouse", "Docking Station", "Battery Replacement"],
    "Software": ["ERP Error", "MS Office Crash", "OS Update Failure", "Antivirus Alert", "License Expired"],
    "Network": ["VPN Disconnect", "Wi-Fi Slow", "LAN Port Down", "Proxy Error", "Firewall Block"],
    "Email": ["Outlook Sync", "Spam Filter", "Shared Mailbox", "Attachment Limit", "Calendar Invite"],
    "Access Management": ["Password Reset", "MFA Token", "Folder Permission", "New User Onboarding", "Role Change"],
    "Printer": ["Paper Jam", "Driver Missing", "Toner Empty", "Network Printer Offline", "Scan to Email"],
    "Other": ["General Inquiry", "Asset Tagging", "Conference Room AV", "Mobile Device Setup"],
}
CAT_WEIGHTS = [0.22, 0.24, 0.16, 0.13, 0.14, 0.07, 0.04]

TEAM_BY_CATEGORY = {
    "Hardware": "Desktop Support",
    "Software": "Application Support",
    "Network": "Network Operations",
    "Email": "Messaging & Collaboration",
    "Access Management": "Identity & Access",
    "Printer": "Print & Facilities IT",
    "Other": "Service Desk Tier 1",
}

AGENTS_BY_TEAM = {
    "Desktop Support": ["Aarav Sharma", "Priya Nair", "Rohan Verma"],
    "Application Support": ["Sneha Kulkarni", "Vikram Joshi", "Ananya Iyer"],
    "Network Operations": ["Karthik Reddy", "Meera Menon", "Siddharth Rao"],
    "Messaging & Collaboration": ["Neha Gupta", "Arjun Malhotra"],
    "Identity & Access": ["Divya Kapoor", "Rahul Deshmukh"],
    "Print & Facilities IT": ["Pooja Bansal", "Karan Tiwari"],
    "Service Desk Tier 1": ["Nikhil Chatterjee", "Ritu Saxena"],
}

FIRST_NAMES = [
    "Aditya", "Bhavna", "Chetan", "Deepak", "Esha", "Farhan", "Gaurav", "Harsh",
    "Ishita", "Jatin", "Kavita", "Lokesh", "Manish", "Nandini", "Omkar", "Pallavi",
    "Qasim", "Rashmi", "Saurabh", "Tanvi", "Uday", "Varun", "Wasim", "Yash", "Zoya",
]
LAST_NAMES = [
    "Agarwal", "Bhatt", "Chauhan", "Dixit", "Goyal", "Hegde", "Jain", "Khanna",
    "Mishra", "Natarajan", "Oberoi", "Pandey", "Rathore", "Sengupta", "Tripathi",
]

PRIORITIES = ["Critical", "High", "Medium", "Low"]
PRIORITY_WEIGHTS = [0.08, 0.22, 0.45, 0.25]
SLA_MAP = {"Critical": 2, "High": 4, "Medium": 8, "Low": 24}

STATUSES = ["Closed", "Resolved", "In Progress", "Open"]
STATUS_WEIGHTS = [0.62, 0.23, 0.09, 0.06]


def generate_employees(n=60):
    employees = []
    for i in range(1, n + 1):
        emp_id = f"EMP-{100 + i}"
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        dept = random.choices(DEPARTMENTS, weights=DEPT_WEIGHTS, k=1)[0]
        employees.append((emp_id, name, dept))
    return employees


def random_created_date():
    total_seconds = int((END_DATE - START_DATE).total_seconds())
    offset = random.randint(0, total_seconds)
    dt = START_DATE + timedelta(seconds=offset)
    # Bias towards business hours (8 AM - 7 PM) on ~80% of tickets, off-hours on ~20%
    if random.random() < 0.80:
        hour = random.randint(8, 18)
        minute = random.randint(0, 59)
        dt = dt.replace(hour=hour, minute=minute, second=0)
    else:
        dt = dt.replace(second=0)
    return dt


def generate_tickets():
    employees = generate_employees(60)
    records = []

    for idx in range(1, NUM_BASE_TICKETS + 1):
        ticket_id = f"TKT-{1000 + idx}"
        emp_id, emp_name, dept = random.choice(employees)

        category = random.choices(list(CATEGORIES.keys()), weights=CAT_WEIGHTS, k=1)[0]
        subcategory = random.choice(CATEGORIES[category])
        priority = random.choices(PRIORITIES, weights=PRIORITY_WEIGHTS, k=1)[0]
        sla_hours = SLA_MAP[priority]
        status = random.choices(STATUSES, weights=STATUS_WEIGHTS, k=1)[0]

        team = TEAM_BY_CATEGORY[category]
        agent = random.choice(AGENTS_BY_TEAM[team])

        created_dt = random_created_date()

        # Reopened count: ~9% of tickets are reopened (only if not Open)
        reopened_count = 0
        if status in ("Resolved", "Closed", "In Progress") and random.random() < 0.09:
            reopened_count = random.choices([1, 2, 3], weights=[0.75, 0.20, 0.05], k=1)[0]

        # First response time
        if status == "Open" and random.random() < 0.55:
            first_resp_dt = None
        else:
            # First response within 5 mins to 3 hours depending on priority
            resp_scale = {"Critical": 0.4, "High": 0.9, "Medium": 1.8, "Low": 4.0}[priority]
            resp_hours = max(0.08, np.random.exponential(scale=resp_scale))
            first_resp_dt = created_dt + timedelta(hours=round(float(resp_hours), 2))

        # Resolution & Closed dates
        if status in ("Resolved", "Closed"):
            # ~75% meet SLA, ~25% breach SLA (higher breach rate for Critical/High)
            breach_prob = {"Critical": 0.32, "High": 0.28, "Medium": 0.22, "Low": 0.16}[priority]
            if random.random() < breach_prob:
                # Breach SLA: 1.05x to 2.8x of SLA_Hours
                res_hours = round(sla_hours * random.uniform(1.05, 2.80), 2)
            else:
                # Meet SLA: 0.15x to 0.96x of SLA_Hours
                res_hours = round(max(0.25, sla_hours * random.uniform(0.15, 0.96)), 2)

            # Ensure Resolved_Date is >= First_Response_Date
            resolved_dt = created_dt + timedelta(hours=res_hours)
            if first_resp_dt is not None and resolved_dt < first_resp_dt:
                resolved_dt = first_resp_dt + timedelta(minutes=random.randint(10, 45))
                res_hours = round((resolved_dt - created_dt).total_seconds() / 3600.0, 2)

            sla_status = "Breached" if res_hours > sla_hours else "Met"

            if status == "Closed":
                close_delay_hours = random.uniform(0.5, 48.0)
                closed_dt = resolved_dt + timedelta(hours=round(close_delay_hours, 2))
            else:
                closed_dt = None

            # Feedback rating (1-5), higher when SLA is met
            if sla_status == "Met":
                rating = random.choices([3, 4, 5], weights=[0.15, 0.40, 0.45], k=1)[0]
            else:
                rating = random.choices([1, 2, 3, 4], weights=[0.25, 0.35, 0.30, 0.10], k=1)[0]
        else:
            resolved_dt = None
            closed_dt = None
            res_hours = None
            sla_status = "Pending"
            rating = None

        records.append({
            "Ticket_ID": ticket_id,
            "Employee_ID": emp_id,
            "Employee_Name": emp_name,
            "Department": dept,
            "Ticket_Category": category,
            "Ticket_Subcategory": subcategory,
            "Priority": priority,
            "Ticket_Status": status,
            "Created_Date": created_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "First_Response_Date": first_resp_dt.strftime("%Y-%m-%d %H:%M:%S") if first_resp_dt else None,
            "Resolved_Date": resolved_dt.strftime("%Y-%m-%d %H:%M:%S") if resolved_dt else None,
            "Closed_Date": closed_dt.strftime("%Y-%m-%d %H:%M:%S") if closed_dt else None,
            "Assigned_Team": team,
            "Assigned_Agent": agent,
            "Reopened_Count": reopened_count,
            "SLA_Hours": sla_hours,
            "Resolution_Hours": res_hours,
            "SLA_Status": sla_status,
            "Feedback_Rating": rating,
        })

    df = pd.DataFrame(records)

    # ---------------------------------------------------------
    # Inject intentional data-quality issues for validation
    # ---------------------------------------------------------

    # 1. Missing Closed_Date on some 'Closed' tickets (10 rows)
    closed_indices = df[df["Ticket_Status"] == "Closed"].index.tolist()
    for i in random.sample(closed_indices, min(10, len(closed_indices))):
        df.loc[i, "Closed_Date"] = None

    # 2. Missing values in Department (6 rows), Assigned_Agent (5 rows), Feedback_Rating on Closed (25 rows)
    for i in random.sample(range(len(df)), 6):
        df.loc[i, "Department"] = None
    for i in random.sample(range(len(df)), 5):
        df.loc[i, "Assigned_Agent"] = None
    for i in random.sample(closed_indices, min(25, len(closed_indices))):
        df.loc[i, "Feedback_Rating"] = None

    # 3. Invalid dates (unparseable strings + Resolved_Date < Created_Date)
    # 3 unparseable Created_Date rows
    invalid_date_indices = random.sample(range(len(df)), 3)
    df.loc[invalid_date_indices[0], "Created_Date"] = "2026-13-45 10:00:00"
    df.loc[invalid_date_indices[1], "Created_Date"] = "INVALID_DATE"
    df.loc[invalid_date_indices[2], "Created_Date"] = "31/02/2026 09:30"

    # 3 rows where Resolved_Date is before Created_Date
    resolved_indices = df[df["Ticket_Status"].isin(["Resolved", "Closed"])].index.tolist()
    neg_dur_indices = random.sample([idx for idx in resolved_indices if idx not in invalid_date_indices], 3)
    for idx in neg_dur_indices:
        c_dt = pd.to_datetime(df.loc[idx, "Created_Date"])
        bad_res = c_dt - timedelta(hours=random.randint(2, 10))
        df.loc[idx, "Resolved_Date"] = bad_res.strftime("%Y-%m-%d %H:%M:%S")

    # 4. Invalid Priority and Status records (4 rows)
    clean_pool = [i for i in range(len(df)) if i not in invalid_date_indices + neg_dur_indices]
    bad_val_indices = random.sample(clean_pool, 4)
    df.loc[bad_val_indices[0], "Priority"] = "Urgent"
    df.loc[bad_val_indices[1], "Priority"] = "Unknown"
    df.loc[bad_val_indices[2], "Ticket_Status"] = "Cancelled"
    df.loc[bad_val_indices[3], "Ticket_Status"] = "On Hold"

    # 5. Duplicate Ticket_ID records (15 duplicate rows appended)
    dup_rows = df.sample(n=15, random_state=RANDOM_SEED).copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle slightly? Keep mostly ordered by Ticket_ID but mix duplicates in
    df = df.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)

    return df


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "data", "raw", "helpdesk_tickets.csv")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_raw = generate_tickets()
    df_raw.to_csv(output_path, index=False)
    print(f"Generated {len(df_raw)} rows -> {output_path}")
    print("Columns:", list(df_raw.columns))

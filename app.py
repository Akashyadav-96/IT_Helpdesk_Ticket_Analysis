"""
IT Help-Desk Ticket Analytics Dashboard (Streamlit)
----------------------------------------------------
Interactive dashboard built from data/processed/helpdesk_cleaned.csv.
Run with: streamlit run app.py
"""

import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="IT Help-Desk Ticket Analytics Dashboard",
    page_icon="🎫",
    layout="wide",
)

# Blue, White & Grey styling
st.markdown(
    """
    <style>
    .main { background-color: #F4F6F9; }
    .stMetric {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2B6CB0;
        padding: 12px 16px;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "processed", "helpdesk_cleaned.csv")
    df = pd.read_csv(csv_path)
    df["Created_Date"] = pd.to_datetime(df["Created_Date"])
    return df


df = load_data()

# Header
st.markdown(
    "<h1 style='color:#1B365D; margin-bottom:0;'>IT HELP-DESK TICKET ANALYTICS DASHBOARD</h1>"
    "<p style='color:#64748B; margin-top:4px;'>Operations, IT &amp; Supply Chain | Jun 2026 – Nov 2026</p>",
    unsafe_allow_html=True,
)

# Sidebar Slicers
st.sidebar.header("Interactive Slicers")

months = sorted(df["Created_Month"].dropna().unique().tolist())
sel_months = st.sidebar.multiselect("Month", months, default=months)

prio_order = ["Critical", "High", "Medium", "Low"]
sel_prios = st.sidebar.multiselect("Priority", prio_order, default=prio_order)

depts = sorted(df["Department"].dropna().unique().tolist())
sel_depts = st.sidebar.multiselect("Department", depts, default=depts)

cats = sorted(df["Ticket_Category"].dropna().unique().tolist())
sel_cats = st.sidebar.multiselect("Ticket Category", cats, default=cats)

statuses = ["Closed", "Resolved", "In Progress", "Open"]
sel_statuses = st.sidebar.multiselect("Ticket Status", statuses, default=statuses)

filtered = df[
    df["Created_Month"].isin(sel_months)
    & df["Priority"].isin(sel_prios)
    & df["Department"].isin(sel_depts)
    & df["Ticket_Category"].isin(sel_cats)
    & df["Ticket_Status"].isin(sel_statuses)
].copy()

resolved = filtered[filtered["Ticket_Status"].isin(["Resolved", "Closed"])]
unresolved = filtered[filtered["Ticket_Status"].isin(["Open", "In Progress"])]

# KPI Cards
total_tickets = len(filtered)
resolved_count = len(resolved)
open_count = len(unresolved)
avg_res = round(float(resolved["Resolution_Hours"].mean()), 2) if resolved_count > 0 else 0.0
breached_count = int((resolved["SLA_Status"] == "Breached").sum())
sla_breach_pct = round((breached_count / resolved_count) * 100, 2) if resolved_count > 0 else 0.0
reopened_count = int(filtered["Is_Reopened"].sum()) if "Is_Reopened" in filtered.columns else int((filtered["Reopened_Count"] > 0).sum())

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Tickets", f"{total_tickets:,}")
c2.metric("Resolved Tickets", f"{resolved_count:,}")
c3.metric("Open Tickets", f"{open_count:,}")
c4.metric("Avg Resolution Hrs", f"{avg_res:.2f}h")
c5.metric("SLA Breach %", f"{sla_breach_pct:.2f}%")
c6.metric("Reopened Tickets", f"{reopened_count:,}")

st.divider()

BLUE_PALETTE = ["#1B365D", "#2B6CB0", "#63B3ED", "#CBD5E0"]

# Row 1: Priority Donut & Category Bar
col1, col2 = st.columns(2)

with col1:
    prio_df = filtered["Priority"].value_counts().reindex(prio_order, fill_value=0).reset_index()
    prio_df.columns = ["Priority", "Tickets"]
    fig1 = px.pie(
        prio_df, names="Priority", values="Tickets", hole=0.5,
        title="1. Tickets by Priority",
        color="Priority",
        color_discrete_map={"Critical": "#1B365D", "High": "#2B6CB0", "Medium": "#63B3ED", "Low": "#CBD5E0"},
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    cat_df = filtered["Ticket_Category"].value_counts().reset_index()
    cat_df.columns = ["Category", "Tickets"]
    fig2 = px.bar(
        cat_df.sort_values("Tickets"), x="Tickets", y="Category", orientation="h",
        title="2. Tickets by Category", color_discrete_sequence=["#2B6CB0"],
    )
    st.plotly_chart(fig2, use_container_width=True)

# Row 2: Monthly Trend & SLA Donut
col3, col4 = st.columns(2)

with col3:
    month_df = filtered.groupby("Created_Month")["Ticket_ID"].count().reset_index()
    month_df.columns = ["Month", "Tickets"]
    fig3 = px.line(
        month_df.sort_values("Month"), x="Month", y="Tickets", markers=True,
        title="3. Monthly Ticket Trend", color_discrete_sequence=["#2B6CB0"],
    )
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    sla_df = resolved["SLA_Status"].value_counts().reset_index()
    sla_df.columns = ["SLA_Status", "Tickets"]
    fig4 = px.pie(
        sla_df, names="SLA_Status", values="Tickets", hole=0.5,
        title="4. SLA Met vs Breached (Resolved/Closed)",
        color="SLA_Status",
        color_discrete_map={"Met": "#2B6CB0", "Breached": "#D9534F"},
    )
    st.plotly_chart(fig4, use_container_width=True)

# Row 3: Department Bar & Avg Resolution by Priority
col5, col6 = st.columns(2)

with col5:
    dept_df = filtered["Department"].value_counts().reset_index()
    dept_df.columns = ["Department", "Tickets"]
    fig5 = px.bar(
        dept_df.sort_values("Tickets"), x="Tickets", y="Department", orientation="h",
        title="5. Department-wise Tickets", color_discrete_sequence=["#1B365D"],
    )
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    avg_df = resolved.groupby("Priority")["Resolution_Hours"].mean().reindex(prio_order).reset_index()
    avg_df.columns = ["Priority", "Avg_Resolution_Hours"]
    fig6 = px.bar(
        avg_df, x="Priority", y="Avg_Resolution_Hours",
        title="6. Average Resolution Time by Priority (Hours)",
        color_discrete_sequence=["#2B6CB0"],
    )
    st.plotly_chart(fig6, use_container_width=True)

# Row 4: Ticket Status & Reopened Tickets
col7, col8 = st.columns(2)

with col7:
    stat_df = filtered["Ticket_Status"].value_counts().reset_index()
    stat_df.columns = ["Status", "Tickets"]
    fig7 = px.bar(
        stat_df, x="Status", y="Tickets",
        title="7. Ticket Status Distribution", color_discrete_sequence=["#4A90E2"],
    )
    st.plotly_chart(fig7, use_container_width=True)

with col8:
    reop_df = filtered.groupby("Ticket_Category")["Is_Reopened"].sum().reset_index()
    reop_df.columns = ["Category", "Reopened_Tickets"]
    fig8 = px.bar(
        reop_df.sort_values("Reopened_Tickets", ascending=False),
        x="Category", y="Reopened_Tickets",
        title="8. Reopened Tickets by Category", color_discrete_sequence=["#2B6CB0"],
    )
    st.plotly_chart(fig8, use_container_width=True)

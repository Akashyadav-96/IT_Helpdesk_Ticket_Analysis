"""
IT Help-Desk Ticket Analytics Dashboard
"""

import os

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="IT Help-Desk Ticket Analytics",
    page_icon=":material/support_agent:",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "processed", "helpdesk_cleaned.csv")
    df = pd.read_csv(csv_path)
    df["Created_Date"] = pd.to_datetime(df["Created_Date"])
    return df


def echarts_bar(df: pd.DataFrame, x: str, y: str, alt: str, horizontal: bool = False):
    if horizontal:
        axis = {
            "xAxis": {"type": "value"},
            "yAxis": {"type": "category", "data": df[x].tolist()},
        }
        encode = {"x": y, "y": x}
    else:
        axis = {
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
        }
        encode = {"x": x, "y": y}

    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": df},
            **axis,
            "series": [{"type": "bar", "encode": encode}],
        },
        height=300,
        alt=alt,
    )


df = load_data()

st.title("IT help-desk ticket analytics", icon=":material/support_agent:")
st.caption("Operations, IT and Supply Chain | Jun 2026-Nov 2026")

st.sidebar.header("Filters")
months = sorted(df["Created_Month"].dropna().unique())
priorities = ["Critical", "High", "Medium", "Low"]
departments = sorted(df["Department"].dropna().unique())
categories = sorted(df["Ticket_Category"].dropna().unique())
statuses = ["Closed", "Resolved", "In Progress", "Open"]

selected_months = st.sidebar.multiselect("Month", months, default=months, key="month")
selected_priorities = st.sidebar.multiselect(
    "Priority", priorities, default=priorities, key="priority"
)
selected_departments = st.sidebar.multiselect(
    "Department", departments, default=departments, key="department"
)
selected_categories = st.sidebar.multiselect(
    "Ticket category", categories, default=categories, key="category"
)
selected_statuses = st.sidebar.multiselect(
    "Ticket status", statuses, default=statuses, key="status"
)

filtered = df[
    df["Created_Month"].isin(selected_months)
    & df["Priority"].isin(selected_priorities)
    & df["Department"].isin(selected_departments)
    & df["Ticket_Category"].isin(selected_categories)
    & df["Ticket_Status"].isin(selected_statuses)
].copy()

resolved = filtered[filtered["Ticket_Status"].isin(["Resolved", "Closed"])]
unresolved = filtered[filtered["Ticket_Status"].isin(["Open", "In Progress"])]
resolved_count = len(resolved)
breached_count = int((resolved["SLA_Status"] == "Breached").sum())
sla_breach_pct = (
    round(breached_count / resolved_count * 100, 2) if resolved_count else 0.0
)
avg_resolution = (
    round(float(resolved["Resolution_Hours"].mean()), 2) if resolved_count else 0.0
)
reopened_count = int(filtered["Is_Reopened"].sum())

overview, analysis, operations = st.tabs(
    ["Portfolio overview", "SLA and trends", "Ticket operations"]
)

with overview:
    with st.container(horizontal=True):
        st.metric("Total tickets", f"{len(filtered):,}", border=True)
        st.metric("Resolved or closed", f"{resolved_count:,}", border=True)
        st.metric("Open or in progress", f"{len(unresolved):,}", border=True)
        st.metric("Average resolution", f"{avg_resolution:.2f}h", border=True)
        st.metric("SLA breach rate", f"{sla_breach_pct:.2f}%", border=True)
        st.metric("Reopened tickets", f"{reopened_count:,}", border=True)

    col1, col2 = st.columns(2)
    with col1:
        prio_df = (
            filtered["Priority"]
            .value_counts()
            .reindex(priorities, fill_value=0)
            .rename_axis("Priority")
            .reset_index(name="Tickets")
        )
        with st.container(border=True):
            st.subheader("Tickets by priority")
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "item"},
                    "legend": {"bottom": 0},
                    "dataset": {"source": prio_df},
                    "series": [
                        {
                            "type": "pie",
                            "radius": ["40%", "70%"],
                            "encode": {"itemName": "Priority", "value": "Tickets"},
                        }
                    ],
                },
                height=300,
                alt="Ticket distribution by priority",
            )

    with col2:
        cat_df = (
            filtered["Ticket_Category"]
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Tickets")
            .sort_values("Tickets")
        )
        with st.container(border=True):
            st.subheader("Tickets by category")
            echarts_bar(
                cat_df,
                "Category",
                "Tickets",
                "Ticket volume by category",
                horizontal=True,
            )

with analysis:
    col1, col2 = st.columns(2)
    with col1:
        month_df = (
            filtered.groupby("Created_Month", as_index=False)["Ticket_ID"]
            .count()
            .rename(columns={"Created_Month": "Month", "Ticket_ID": "Tickets"})
            .sort_values("Month")
        )
        with st.container(border=True):
            st.subheader("Monthly ticket trend")
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": month_df},
                    "xAxis": {"type": "category"},
                    "yAxis": {"type": "value"},
                    "series": [
                        {
                            "type": "line",
                            "smooth": True,
                            "showSymbol": True,
                            "encode": {"x": "Month", "y": "Tickets"},
                        }
                    ],
                },
                height=300,
                alt="Monthly ticket trend",
            )

    with col2:
        sla_df = (
            resolved["SLA_Status"]
            .value_counts()
            .rename_axis("SLA status")
            .reset_index(name="Tickets")
        )
        with st.container(border=True):
            st.subheader("SLA met versus breached")
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "item"},
                    "legend": {"bottom": 0},
                    "dataset": {"source": sla_df},
                    "series": [
                        {
                            "type": "pie",
                            "radius": ["40%", "70%"],
                            "encode": {"itemName": "SLA status", "value": "Tickets"},
                        }
                    ],
                },
                height=300,
                alt="SLA met and breached ticket counts",
            )

    avg_df = (
        resolved.groupby("Priority", as_index=False)["Resolution_Hours"]
        .mean()
        .rename(columns={"Resolution_Hours": "Average hours"})
        .set_index("Priority")
        .reindex(priorities)
        .reset_index()
    )
    with st.container(border=True):
        st.subheader("Average resolution time by priority")
        echarts_bar(
            avg_df,
            "Priority",
            "Average hours",
            "Average resolution time in hours for each priority",
        )

with operations:
    col1, col2 = st.columns(2)
    with col1:
        dept_df = (
            filtered["Department"]
            .value_counts()
            .rename_axis("Department")
            .reset_index(name="Tickets")
            .sort_values("Tickets")
        )
        with st.container(border=True):
            st.subheader("Tickets by department")
            echarts_bar(
                dept_df,
                "Department",
                "Tickets",
                "Ticket volume by department",
                horizontal=True,
            )

    with col2:
        status_df = (
            filtered["Ticket_Status"]
            .value_counts()
            .rename_axis("Status")
            .reset_index(name="Tickets")
        )
        with st.container(border=True):
            st.subheader("Ticket status distribution")
            echarts_bar(
                status_df,
                "Status",
                "Tickets",
                "Distribution of ticket statuses",
            )

    reopened_df = (
        filtered.groupby("Ticket_Category", as_index=False)["Is_Reopened"]
        .sum()
        .rename(columns={"Ticket_Category": "Category", "Is_Reopened": "Reopened"})
        .sort_values("Reopened", ascending=False)
    )
    with st.container(border=True):
        st.subheader("Reopened tickets by category")
        echarts_bar(
            reopened_df,
            "Category",
            "Reopened",
            "Reopened ticket count by category",
        )

    st.caption(
        "Descriptive analysis only. Findings describe the supplied synthetic dataset "
        "and should not be interpreted as live operational forecasts."
    )

# Power BI Dashboard Design & Build Guide

> **Note:** Power BI Desktop (`.pbix`) is a proprietary Windows desktop application that cannot be automated headlessly without the GUI. Follow the step-by-step instructions below to build and save `IT_Helpdesk_Dashboard.pbix` using the cleaned dataset (`data/processed/helpdesk_cleaned.csv`) or the Oracle SQL view (`VW_HELPDESK_TICKET_ANALYTICS`).

---

## 1. Dashboard Title & Theme
- **Title:** `IT HELP-DESK TICKET ANALYTICS DASHBOARD`
- **Color Palette (Blue, White & Grey Theme):**
  - Primary Dark Blue: `#1B365D` (Header, titles, primary bars)
  - Accent Medium Blue: `#2B6CB0` (Charts, KPI accents)
  - Light Blue: `#90CDF4` (Secondary series)
  - Alert Red/Coral (for SLA Breached): `#D9534F`
  - Background: `#F4F6F9` (Light grey canvas)
  - Card Background: `#FFFFFF` (White cards with subtle border `#E2E8F0`)

---

## 2. Data Connection Setup
1. Open **Power BI Desktop**.
2. Click **Get Data** → **Text/CSV** and select `data/processed/helpdesk_cleaned.csv` (or **Oracle Database** → `VW_HELPDESK_TICKET_ANALYTICS`).
3. Click **Transform Data** to verify column types in Power Query:
   - `Created_Date`, `First_Response_Date`, `Resolved_Date`, `Closed_Date` → **Date/Time**
   - `SLA_Hours`, `Reopened_Count`, `Feedback_Rating` → **Whole Number**
   - `Resolution_Hours`, `Open_Age_Hours` → **Decimal Number**
   - `Is_Weekend`, `Is_Reopened`, `Is_Overdue` → **True/False**
4. Click **Close & Apply**.
5. Create a dedicated **DAX Measures** table or add the measures from `powerbi/dashboard_measures.dax` into the `helpdesk_cleaned` table.
   - Format `SLA Breach Percentage` and `Reopened Ticket Percentage` as **Percentage (2 decimal places)**.
   - Format `Average Resolution Hours` as **Decimal Number (2 decimal places)**.

---

## 3. Top Row: KPI Cards (6 Cards)
Place 6 **Card** visuals across the top row beneath the dashboard title banner:
1. **Total Tickets** → `[Total Tickets]`
2. **Resolved Tickets** → `[Resolved Tickets]`
3. **Open Tickets** → `[Open Tickets]`
4. **Average Resolution Hours** → `[Average Resolution Hours]`
5. **SLA Breach Percentage** → `[SLA Breach Percentage]`
6. **Reopened Tickets** → `[Reopened Ticket Count]`

---

## 4. Left Panel: Interactive Slicers
Add a vertical slicer panel on the left (or horizontal bar under KPIs):
1. **Date Slicer:** `Created_Date` (Between / Date Hierarchy: Year → Month)
2. **Priority Slicer:** `Priority` (Dropdown / Tile)
3. **Department Slicer:** `Department` (Dropdown with Search)
4. **Category Slicer:** `Ticket_Category` (Dropdown)
5. **Ticket Status Slicer:** `Ticket_Status` (Tile / List)

---

## 5. Main Visuals Grid (8 Charts)
Arrange the following visuals in a clean 2-page or 2x4 grid layout:

1. **Tickets by Priority (Donut Chart)**
   - Legend: `Priority`
   - Values: `[Total Tickets]`
   - Colors: Critical (`#1B365D`), High (`#2B6CB0`), Medium (`#63B3ED`), Low (`#CBD5E0`)

2. **Tickets by Category (Clustered Bar Chart)**
   - Y-Axis: `Ticket_Category` → Drill-down level 2: `Ticket_Subcategory`
   - X-Axis: `[Total Tickets]`
   - Enable **Drill Down** so users can click any category to inspect subcategories.

3. **Monthly Ticket Trend (Line Chart)**
   - X-Axis: `Created_Date` (Date Hierarchy: Month) or `Created_Month`
   - Y-Axis: `[Total Tickets]`
   - Turn on **Data labels** and **Markers**.

4. **SLA Met vs Breached (Donut Chart)**
   - Legend: `SLA_Status` (Filter out `"Pending"` at visual level so only `"Met"` and `"Breached"` appear)
   - Values: `[Resolved Tickets]`
   - Colors: Met (`#2B6CB0`), Breached (`#D9534F`)

5. **Department-wise Tickets (Clustered Bar Chart)**
   - Y-Axis: `Department`
   - X-Axis: `[Total Tickets]`

6. **Average Resolution Time by Priority (Clustered Column Chart)**
   - X-Axis: `Priority`
   - Y-Axis: `[Average Resolution Hours]`
   - Add a reference line or tooltip showing `SLA_Hours` target.

7. **Ticket Status Distribution (Stacked Bar or Column Chart)**
   - X-Axis: `Ticket_Status`
   - Y-Axis: `[Total Tickets]`

8. **Reopened Tickets Analysis (Clustered Bar Chart)**
   - Y-Axis: `Ticket_Category` (with drill-down to `Assigned_Team` / `Assigned_Agent`)
   - X-Axis: `[Reopened Ticket Count]`

---

## 6. Save & Verify
1. Test each slicer and verify that the KPI cards update dynamically and match the figures in `reports/analysis_summary.txt`.
2. Save the file as `powerbi/IT_Helpdesk_Dashboard.pbix`.

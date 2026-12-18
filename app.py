
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from sqlalchemy import text
from dotenv import load_dotenv
from Src.database import get_database_engine

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Supply Chain Management Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv(override=True)

# =========================================================
# 2. DESIGN / CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f3f5fa;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #100b25 0%, #17112e 100%);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] .stRadio label {
    padding: 10px 12px;
    border-radius: 8px;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

.dashboard-header {
    background: linear-gradient(110deg, #160d35, #382078);
    padding: 24px 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 22px;
    box-shadow: 0 5px 18px rgba(30, 20, 70, 0.15);
}

.dashboard-header h1 {
    color: white;
    font-size: 27px;
    margin: 0;
    font-weight: 800;
}

.dashboard-header p {
    color: #ded8f5;
    margin: 7px 0 0 0;
    font-size: 13px;
}

.kpi-card {
    background: white;
    border-radius: 14px;
    padding: 17px 15px;
    min-height: 120px;
    box-shadow: 0 3px 12px rgba(30, 40, 70, 0.07);
    border: 1px solid #e9eaf2;
}

.kpi-label {
    color: #73798b;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 12px;
}

.kpi-value {
    color: #20134c;
    font-size: 27px;
    font-weight: 800;
}

.kpi-note {
    color: #8a8fa0;
    font-size: 10px;
    margin-top: 7px;
}

.section-heading {
    color: #20134c;
    font-size: 19px;
    font-weight: 800;
    margin-top: 20px;
    margin-bottom: 12px;
}

.chart-panel {
    background: white;
    border-radius: 14px;
    padding: 12px;
    border: 1px solid #e9eaf2;
    box-shadow: 0 3px 12px rgba(30, 40, 70, 0.05);
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e9eaf2;
    border-radius: 12px;
    padding: 15px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. DATABASE CONNECTION
# =========================================================

@st.cache_resource
def get_engine():
    return get_database_engine()


@st.cache_data(ttl=600)
def load_data():

    engine = get_engine()

    with engine.connect() as connection:
        df = pd.read_sql_query(
            text("SELECT * FROM public.supply_chain"),
            connection
        )

    return df


try:
    df = load_data()

except Exception as error:
    st.error("Unable to connect to PostgreSQL or load the dataset.")
    st.code(str(error))
    st.stop()


if df.empty:
    st.warning("No records available in the database.")
    st.stop()


# =========================================================
# 4. DATA PREPARATION
# =========================================================

required_columns = [
    "order_id",
    "customer_id",
    "category_name",
    "market",
    "order_region",
    "order_item_quantity",
    "order_item_total",
    "delivery_status",
    "late_delivery_risk",
    "shipping_mode",
    "days_for_shipping_real",
    "days_for_shipment_scheduled",
    "order_date_dateorders"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error("Some expected database columns are missing.")
    st.write("Missing columns:", missing_columns)
    st.write("Available columns:", df.columns.tolist())
    st.stop()


numeric_columns = [
    "order_item_quantity",
    "order_item_total",
    "order_profit_per_order",
    "late_delivery_risk",
    "days_for_shipping_real",
    "days_for_shipment_scheduled"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")


df["order_date_dateorders"] = pd.to_datetime(
    df["order_date_dateorders"],
    errors="coerce"
)

df["Year"] = df["order_date_dateorders"].dt.year
df["Month"] = df["order_date_dateorders"].dt.strftime("%b")
df["Month_Number"] = df["order_date_dateorders"].dt.month

df["Shipping_Delay"] = (
    df["days_for_shipping_real"]
    - df["days_for_shipment_scheduled"]
)

# On-time delivery: actual shipping duration is no longer
# than the scheduled shipping duration.
df["On_Time"] = (
    df["days_for_shipping_real"]
    <= df["days_for_shipment_scheduled"]
)

# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown(
    "<h1 style='text-align:center;font-size:27px;'>📦</h1>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<h3 style='text-align:center;'>SUPPLY CHAIN</h3>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='text-align:center;color:#bcb2dc !important;"
    "font-size:11px;'>BUSINESS INTELLIGENCE</p>",
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Sales Analysis",
        "Product Analysis",
        "Logistics Analysis",
        "Geographic Analysis",
        "Detailed Data"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### 📅 Dashboard Filters")

# =========================================================
# 6. FILTERS
# =========================================================

filtered_df = df.copy()

available_years = sorted(
    df["Year"].dropna().astype(int).unique().tolist()
)

if available_years:
    selected_years = st.sidebar.multiselect(
        "Year",
        available_years,
        default=available_years
    )
    filtered_df = filtered_df[
        filtered_df["Year"].isin(selected_years)
    ]

available_months = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

selected_months = st.sidebar.multiselect(
    "Month",
    available_months,
    default=available_months
)

filtered_df = filtered_df[
    filtered_df["Month"].isin(selected_months)
]

for column, label in [
    ("market", "Market"),
    ("order_region", "Region"),
    ("shipping_mode", "Shipping Mode"),
    ("category_name", "Product Category")
]:
    options = sorted(
        filtered_df[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options,
        default=options
    )

    filtered_df = filtered_df[
        filtered_df[column].isin(selected)
    ]

st.sidebar.caption(
    "Data source: DataCo SMART SUPPLY CHAIN"
)

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# =========================================================
# 7. KPI CALCULATIONS
# =========================================================

total_orders = filtered_df["order_id"].nunique()

total_customers = filtered_df["customer_id"].nunique()

total_revenue = filtered_df["order_item_total"].sum()

total_profit = (
    filtered_df["order_profit_per_order"].sum()
    if "order_profit_per_order" in filtered_df.columns
    else 0
)

total_units = filtered_df["order_item_quantity"].sum()

on_time_rate = filtered_df["On_Time"].mean() * 100

late_risk_rate = (
    filtered_df["late_delivery_risk"].mean() * 100
)

average_shipping = filtered_df[
    "days_for_shipping_real"
].mean()

# =========================================================
# 8. REUSABLE KPI CARD
# =========================================================

def kpi_card(label, value, note=""):

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# 9. REUSABLE GAUGE
# =========================================================

def create_gauge(value, title, color):

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=max(0, min(float(value), 100)),
            number={"suffix": "%", "font": {"size": 25}},
            title={"text": title, "font": {"size": 13}},
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickwidth": 1
                },
                "bar": {"color": color},
                "bgcolor": "white",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "#f2f2f5"},
                    {"range": [50, 80], "color": "#e9e7f7"},
                    {"range": [80, 100], "color": "#e2f3e9"}
                ]
            }
        )
    )

    fig.update_layout(
        height=210,
        margin=dict(l=20, r=20, t=45, b=10),
        paper_bgcolor="white",
        font={"color": "#25184d"}
    )

    return fig


# =========================================================
# 10. DASHBOARD HEADER
# =========================================================

st.markdown(
    """
    <div class="dashboard-header">
        <h1>📦 Supply Chain Management Dashboard</h1>
        <p>Sales • Inventory Demand • Delivery • Logistics Performance</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.caption(
    f"Showing {len(filtered_df):,} filtered records"
)

# =========================================================
# 11. OVERVIEW PAGE
# =========================================================

if page == "Overview":

    st.markdown(
        '<div class="section-heading">Executive Overview</div>',
        unsafe_allow_html=True
    )

    # KPI CARDS
    k1, k2, k3, k4, k5 = st.columns(5)

    with k1:
        kpi_card("TOTAL ORDERS", f"{total_orders:,.0f}", "Unique orders")

    with k2:
        kpi_card("ON-TIME SHIPPING", f"{on_time_rate:.1f}%", "Based on scheduled days")

    with k3:
        kpi_card("LATE DELIVERY RISK", f"{late_risk_rate:.1f}%", "Risk flag percentage")

    with k4:
        kpi_card("TOTAL REVENUE", f"${total_revenue:,.0f}", "Order item revenue")

    with k5:
        kpi_card("TOTAL CUSTOMERS", f"{total_customers:,.0f}", "Unique customers")

    # GAUGES
    st.markdown(
        '<div class="section-heading">Delivery Performance</div>',
        unsafe_allow_html=True
    )

    g1, g2, g3 = st.columns(3)

    with g1:
        st.plotly_chart(
            create_gauge(
                on_time_rate,
                "On-Time Shipping %",
                "#62a943"
            ),
            use_container_width=True
        )

    with g2:
        st.plotly_chart(
            create_gauge(
                late_risk_rate,
                "Late Delivery Risk %",
                "#e6a400"
            ),
            use_container_width=True
        )

    with g3:
        fulfillment_rate = (
            filtered_df["delivery_status"]
            .astype(str)
            .str.lower()
            .str.contains("shipping|delivered|advance", regex=True)
            .mean() * 100
        )

        st.plotly_chart(
            create_gauge(
                fulfillment_rate,
                "Shipping / Fulfillment Status %",
                "#2878b5"
            ),
            use_container_width=True
        )

    # CHARTS
    st.markdown(
        '<div class="section-heading">Business Performance</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        monthly = (
            filtered_df.dropna(subset=["order_date_dateorders"])
            .groupby(["Year", "Month_Number", "Month"], as_index=False)
            ["order_item_total"].sum()
            .sort_values(["Year", "Month_Number"])
        )

        monthly["Period"] = (
            monthly["Year"].astype(int).astype(str)
            + "-"
            + monthly["Month"]
        )

        fig = px.line(
            monthly,
            x="Period",
            y="order_item_total",
            markers=True,
            title="Monthly Revenue Trend",
            color_discrete_sequence=["#5636a5"]
        )

        fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            xaxis_title="Month",
            yaxis_title="Revenue"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        delivery = (
            filtered_df["delivery_status"]
            .value_counts()
            .reset_index()
        )

        delivery.columns = ["Delivery Status", "Records"]

        fig = px.pie(
            delivery,
            names="Delivery Status",
            values="Records",
            hole=0.55,
            title="Delivery Status Distribution",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )

        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:

        category = (
            filtered_df.groupby("category_name", as_index=False)
            ["order_item_total"].sum()
            .nlargest(10, "order_item_total")
        )

        fig = px.bar(
            category.sort_values("order_item_total"),
            x="order_item_total",
            y="category_name",
            orientation="h",
            title="Top 10 Product Categories",
            color="order_item_total",
            color_continuous_scale="Purples"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        warehouse = (
            filtered_df.groupby("order_region", as_index=False)
            ["order_item_total"].sum()
            .sort_values("order_item_total", ascending=False)
        )

        fig = px.bar(
            warehouse,
            x="order_region",
            y="order_item_total",
            title="Revenue by Geographic Region",
            color="order_item_total",
            color_continuous_scale="Teal"
        )

        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 12. SALES ANALYSIS PAGE
# =========================================================

elif page == "Sales Analysis":

    st.header("💰 Sales & Market Analysis")

    st.metric("Total Revenue", f"${total_revenue:,.2f}")
    st.metric("Total Profit", f"${total_profit:,.2f}")

    left, right = st.columns(2)

    with left:

        market = (
            filtered_df.groupby("market", as_index=False)
            ["order_item_total"].sum()
        )

        fig = px.bar(
            market,
            x="market",
            y="order_item_total",
            color="market",
            title="Revenue by Market"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        fig = px.pie(
            market,
            names="market",
            values="order_item_total",
            hole=0.45,
            title="Market Revenue Share"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Sales Performance")

    monthly = (
        filtered_df.dropna(subset=["order_date_dateorders"])
        .groupby(["Year", "Month_Number", "Month"], as_index=False)
        ["order_item_total"].sum()
        .sort_values(["Year", "Month_Number"])
    )

    monthly["Period"] = (
        monthly["Year"].astype(int).astype(str)
        + "-"
        + monthly["Month"]
    )

    fig = px.area(
        monthly,
        x="Period",
        y="order_item_total",
        title="Monthly Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 13. PRODUCT ANALYSIS PAGE
# =========================================================

elif page == "Product Analysis":

    st.header("🛍️ Product & Category Analysis")

    left, right = st.columns(2)

    with left:

        category = (
            filtered_df.groupby("category_name", as_index=False)
            ["order_item_total"].sum()
            .nlargest(10, "order_item_total")
        )

        fig = px.bar(
            category,
            x="order_item_total",
            y="category_name",
            orientation="h",
            title="Top Categories by Revenue"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        quantity = (
            filtered_df.groupby("category_name", as_index=False)
            ["order_item_quantity"].sum()
            .nlargest(10, "order_item_quantity")
        )

        fig = px.bar(
            quantity,
            x="category_name",
            y="order_item_quantity",
            title="Units Sold by Category"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "product_name" in filtered_df.columns:

        products = (
            filtered_df.groupby("product_name", as_index=False)
            ["order_item_quantity"].sum()
            .nlargest(10, "order_item_quantity")
        )

        fig = px.bar(
            products.sort_values("order_item_quantity"),
            x="order_item_quantity",
            y="product_name",
            orientation="h",
            title="Top 10 Products by Units Sold"
        )

        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 14. LOGISTICS ANALYSIS PAGE
# =========================================================

elif page == "Logistics Analysis":

    st.header("🚚 Logistics & Delivery Analysis")

    left, right = st.columns(2)

    with left:

        shipping = (
            filtered_df.groupby("shipping_mode", as_index=False)
            ["days_for_shipping_real"].mean()
        )

        fig = px.bar(
            shipping,
            x="shipping_mode",
            y="days_for_shipping_real",
            color="shipping_mode",
            title="Average Shipping Days by Mode"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        delay = (
            filtered_df.groupby("shipping_mode", as_index=False)
            ["Shipping_Delay"].mean()
        )

        fig = px.bar(
            delay,
            x="shipping_mode",
            y="Shipping_Delay",
            color="shipping_mode",
            title="Average Shipping Delay by Mode"
        )

        st.plotly_chart(fig, use_container_width=True)

    risk = (
        filtered_df.groupby("shipping_mode", as_index=False)
        ["late_delivery_risk"].mean()
    )

    risk["Risk Percentage"] = risk["late_delivery_risk"] * 100

    fig = px.bar(
        risk,
        x="shipping_mode",
        y="Risk Percentage",
        title="Late Delivery Risk by Shipping Mode"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 15. GEOGRAPHIC ANALYSIS PAGE
# =========================================================

elif page == "Geographic Analysis":

    st.header("🌍 Geographic Performance")

    geography = (
        filtered_df.groupby("order_region", as_index=False)
        .agg(
            Revenue=("order_item_total", "sum"),
            Orders=("order_id", "nunique")
        )
        .sort_values("Revenue", ascending=False)
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            geography,
            x="order_region",
            y="Revenue",
            color="Revenue",
            title="Revenue by Region"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        fig = px.pie(
            geography,
            names="order_region",
            values="Orders",
            hole=0.4,
            title="Orders by Region"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        geography,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# 16. DETAILED DATA PAGE
# =========================================================

elif page == "Detailed Data":

    st.header("📋 Supply Chain Order Details")

    st.write(
        f"Total records after filters: {len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df.head(5000),
        use_container_width=True,
        hide_index=True
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered Dataset",
        data=csv,
        file_name="supply_chain_filtered_data.csv",
        mime="text/csv"
    )

# =========================================================
# 17. FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <p style="text-align:center;color:#9297a7;font-size:11px;">
    Supply Chain Management Analytics Dashboard |
    Built using Python, PostgreSQL, Streamlit and Plotly
    </p>
    """,
    unsafe_allow_html=True
)

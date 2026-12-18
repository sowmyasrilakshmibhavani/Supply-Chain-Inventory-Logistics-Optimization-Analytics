
import pandas as pd

def calculate_kpis(df):
    return {
        "total_records": len(df),
        "total_orders": df["order_id"].nunique(),
        "total_customers": df["customer_id"].nunique(),
        "total_products": df["product_card_id"].nunique(),
        "total_units_sold": df["order_item_quantity"].sum(),
        "total_sales": df["order_item_total"].sum(),
        "total_profit": df["order_profit_per_order"].sum(),
        "late_delivery_percentage": (
            df["late_delivery_risk"].mean() * 100
        )
    }

def category_performance(df):
    return (
        df.groupby("category_name")
        .agg(
            total_units=("order_item_quantity", "sum"),
            total_revenue=("order_item_total", "sum")
        )
        .sort_values("total_revenue", ascending=False)
    )

def shipping_performance(df):
    return (
        df.groupby("shipping_mode")
        .agg(
            average_shipping_days=("days_for_shipping_real", "mean"),
            total_orders=("order_id", "nunique")
        )
    )

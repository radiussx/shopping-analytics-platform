from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(
    page_title="Shopping Analytics",
    layout="wide"
)

# -------------------------
# LOAD PRODUCT SNAPSHOT
# -------------------------

latest_file = max(
    Path("data/raw").glob("products_*.parquet")
)

df = pd.read_parquet(latest_file)

# -------------------------
# LOAD PRODUCT HISTORY
# -------------------------

history = pd.read_parquet(
    "data/processed/product_history.parquet"
)

# -------------------------
# LOAD SQLITE DATABASE
# -------------------------

conn = sqlite3.connect(
    "data/processed/grocery.db"
)

grocery_df = pd.read_sql(
    "SELECT * FROM prices",
    conn
)

# -------------------------
# HEADER
# -------------------------

st.title("🛒 Shopping Analytics Dashboard")

# -------------------------
# KPI CARDS
# -------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Products",
        len(df)
    )

with col2:
    st.metric(
        "Average Price",
        round(df["price"].mean(), 2)
    )

with col3:
    st.metric(
        "Categories",
        df["category"].nunique()
    )

# -------------------------
# PRODUCT DATA
# -------------------------

st.subheader("📦 Products")

st.dataframe(
    df,
    use_container_width=True
)

# -------------------------
# CATEGORY ANALYTICS
# -------------------------

st.subheader("📊 Products by Category")

category_counts = (
    df["category"]
    .value_counts()
)

st.bar_chart(category_counts)

# -------------------------
# PRODUCT HISTORY
# -------------------------

st.subheader("📈 Product Analysis")

selected_product = st.selectbox(
    "Select Product",
    sorted(history["title"].unique())
)

product_df = history[
    history["title"] == selected_product
]

st.dataframe(
    product_df,
    use_container_width=True
)

# -------------------------
# GROCERY PRICE COMPARISON
# -------------------------

st.subheader("🛒 Grocery Price Comparison")

comparison_product = st.selectbox(
    "Choose Grocery Product",
    sorted(grocery_df["product"].unique())
)

product_prices = grocery_df[
    grocery_df["product"] == comparison_product
]

st.dataframe(
    product_prices,
    use_container_width=True
)

cheapest = product_prices.loc[
    product_prices["price"].idxmin()
]

st.success(
    f"Cheapest Store: {cheapest['store']} (${cheapest['price']:.2f})"
)

# -------------------------
# BASKET OPTIMIZER
# -------------------------

st.subheader("🛍️ Basket Optimizer")

selected_products = st.multiselect(
    "Select Products",
    sorted(grocery_df["product"].unique())
)

if selected_products:

    basket = grocery_df[
        grocery_df["product"].isin(selected_products)
    ]

    basket_totals = (
        basket.groupby("store")["price"]
        .sum()
        .reset_index()
        .sort_values("price")
    )

    st.dataframe(
        basket_totals,
        use_container_width=True
    )

    cheapest_store = basket_totals.iloc[0]

    savings = (
        basket_totals["price"].max()
        - cheapest_store["price"]
    )

    st.success(
        f"""
        Cheapest Store: {cheapest_store['store']}

        Basket Cost: ${cheapest_store['price']:.2f}

        Savings: ${savings:.2f}
        """
    )

# -------------------------
# STORE ANALYTICS
# -------------------------

st.subheader("🏪 Store Analytics")

store_summary = (
    grocery_df.groupby("store")
    .agg(
        avg_price=("price", "mean"),
        product_count=("product", "count")
    )
    .reset_index()
)

st.dataframe(
    store_summary,
    use_container_width=True
)

st.bar_chart(
    store_summary.set_index("store")["avg_price"]
)

# -------------------------
# STORE RANKINGS
# -------------------------

st.subheader("🥇 Store Rankings")

ranking = (
    grocery_df.groupby("store")["price"]
    .mean()
    .reset_index()
    .sort_values("price")
)

ranking["rank"] = range(
    1,
    len(ranking) + 1
)

st.dataframe(
    ranking,
    use_container_width=True
)

# -------------------------
# CHEAPEST PRODUCTS
# -------------------------

st.subheader("💸 Cheapest Product by Store")

cheapest_products = (
    grocery_df.loc[
        grocery_df.groupby("product")["price"]
        .idxmin()
    ]
)

st.dataframe(
    cheapest_products,
    use_container_width=True
)

# -------------------------
# SQL ANALYTICS
# -------------------------

st.subheader("📊 SQL Analytics")

sql_summary = pd.read_sql(
    """
    SELECT
        store,
        AVG(price) AS avg_price,
        COUNT(*) AS product_count
    FROM prices
    GROUP BY store
    ORDER BY avg_price
    """,
    conn
)

st.dataframe(
    sql_summary,
    use_container_width=True
)

cheapest_store = sql_summary.iloc[0]

st.success(
    f"""
    Cheapest Store Overall: {cheapest_store['store']}

    Average Price: ${cheapest_store['avg_price']:.2f}
    """
)


# -------------------------
# CLOSE DATABASE
# -------------------------

conn.close()
st.subheader("📈 Price Trends")

product_choice = st.selectbox(
    "Trend Product",
    sorted(grocery_df["product"].unique()),
    key="trend_product"
)

trend_df = grocery_df[
    grocery_df["product"] == product_choice
]

trend_df["date"] = pd.to_datetime(
    trend_df["date"]
)

chart_data = (
    trend_df
    .pivot(
        index="date",
        columns="store",
        values="price"
    )
)

st.line_chart(chart_data)
st.subheader("💹 Inflation Analysis")

inflation_rows = []

for product in grocery_df["product"].unique():

    product_data = (
        grocery_df[
            grocery_df["product"] == product
        ]
        .sort_values("date")
    )

    first_price = product_data.iloc[0]["price"]
    last_price = product_data.iloc[-1]["price"]

    inflation = (
        (last_price - first_price)
        / first_price
        * 100
    )

    inflation_rows.append(
        {
            "product": product,
            "inflation_percent": round(
                inflation,
                2
            )
        }
    )

inflation_df = pd.DataFrame(
    inflation_rows
)

st.dataframe(
    inflation_df,
    use_container_width=True
)
st.subheader("🔥 Biggest Savings Opportunities")

savings_df = (
    grocery_df.groupby("product")
    .agg(
        min_price=("price", "min"),
        max_price=("price", "max")
    )
    .reset_index()
)

savings_df["savings"] = (
    savings_df["max_price"]
    - savings_df["min_price"]
)

savings_df = savings_df.sort_values(
    "savings",
    ascending=False
)

st.dataframe(
    savings_df,
    use_container_width=True
)
st.subheader("🏷 Best Store For Each Product")

best_store = grocery_df.loc[
    grocery_df.groupby("product")["price"]
    .idxmin()
]

st.dataframe(
    best_store,
    use_container_width=True
)
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Products",
    len(grocery_df["product"].unique())
)

col2.metric(
    "Stores",
    grocery_df["store"].nunique()
)

col3.metric(
    "Avg Price",
    round(grocery_df["price"].mean(), 2)
)

col4.metric(
    "Max Savings",
    round(
        (
            grocery_df.groupby("product")["price"].max()
            -
            grocery_df.groupby("product")["price"].min()
        ).max(),
        2
    )
)
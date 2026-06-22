import sqlite3
import pandas as pd

df = pd.read_csv(
    "data/processed/grocery_prices.csv"
)

conn = sqlite3.connect(
    "data/processed/grocery.db"
)

df.to_sql(
    "prices",
    conn,
    if_exists="replace",
    index=False
)

conn.close()

print("Database created successfully")
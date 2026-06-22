from pathlib import Path
import pandas as pd

files = list(
    Path("data/raw").glob("products_*.parquet")
)

dfs = []

for file in files:

    df = pd.read_parquet(file)

    dfs.append(df)

history = pd.concat(
    dfs,
    ignore_index=True
)

history.to_parquet(
    "data/processed/product_history.parquet",
    index=False
)

print("Rows:", len(history))
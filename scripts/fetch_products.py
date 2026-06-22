import requests
import pandas as pd
from datetime import datetime

url = "https://fakestoreapi.com/products"

response = requests.get(url)

products = response.json()

df = pd.DataFrame(products)

df["snapshot_date"] = datetime.now()

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

file_name = f"data/raw/products_{timestamp}.parquet"

df.to_parquet(
    file_name,
    index=False
)

print(f"Saved {len(df)} products")
print(file_name)
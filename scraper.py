import io
from datetime import datetime          # NEW
from pathlib import Path               # NEW

import pandas as pd
import requests

URL = "https://kalimatimarket.gov.np/price"

response = requests.get(URL, headers={"User-Agent": "student-project"}, timeout=30)
response.raise_for_status()

tables = pd.read_html(io.StringIO(response.text))
df = tables[0]

df.columns = ["commodity", "unit", "min_price", "max_price", "avg_price"]

nepali_digits = str.maketrans("०१२३४५६७८९", "0123456789")

for col in ["min_price", "max_price", "avg_price"]:
    df[col] = (df[col]
               .str.translate(nepali_digits)
               .str.replace(",", "")
               .str.extract(r"(\d+(?:\.\d+)?)", expand=False)
               .astype(float))

df["unit"] = df["unit"].str.replace(r"[.\s\u200c\u200d]", "", regex=True)
df["unit"] = df["unit"].replace({"केजी": "KG", "दर्जन": "Dozen", "प्रतिगोटा": "Piece"})
df["commodity"] = df["commodity"].str.replace(r"[\u200c\u200d]", "", regex=True).str.strip()

# NEW: translate names into English
names = pd.read_csv("names.csv")
lookup = dict(zip(names["site_name"], names["commodity"]))
df["commodity"] = df["commodity"].replace(lookup)

# NEW: add the date and save
today = datetime.now().date().isoformat()
df.insert(0, "date", today)

folder = Path("data/daily")
folder.mkdir(parents=True, exist_ok=True)
df.to_csv(folder / f"{today}.csv", index=False, encoding="utf-8-sig")

print(df[["commodity", "unit", "avg_price"]].head(15))
print("Saved", len(df), "rows for", today)
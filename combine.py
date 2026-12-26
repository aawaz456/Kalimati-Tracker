import glob
import sqlite3

import pandas as pd

cols = ["date", "commodity", "unit", "min_price", "max_price", "avg_price"]

# File 1: has column names
old1 = pd.read_csv("data/raw/2013-2021.csv")
old1 = old1.rename(columns={"Date": "date", "Commodity": "commodity", "Unit": "unit",
                            "Minimum": "min_price", "Maximum": "max_price",
                            "Average": "avg_price"})

# File 2: no column names, prices like "Rs 60.00", two date styles
old2 = pd.read_csv("data/raw/2021-2023.csv", header=None, dtype=str,
                   names=["commodity", "date", "unit",
                          "min_price", "max_price", "avg_price"])
for col in ["min_price", "max_price", "avg_price"]:
    old2[col] = old2[col].str.replace("Rs", "").astype(float)
slash = old2["date"].str.contains("/")
old2.loc[slash, "date"] = pd.to_datetime(
    old2.loc[slash, "date"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")

# Your scraped days
daily = [pd.read_csv(f) for f in glob.glob("data/daily/*.csv")]

df = pd.concat([old1[cols], old2[cols]] + daily)[cols]

# Clean
df["commodity"] = df["commodity"].str.strip()
df["unit"] = df["unit"].replace({"Kg": "KG", "Doz": "Dozen", "Per Dozen": "Dozen",
                                 "1 Pc": "Piece", "Per Piece": "Piece"})
df = df[df["min_price"] > 0]
df = df.drop_duplicates(["date", "commodity", "unit"])
df = df.sort_values(["date", "commodity"])

with sqlite3.connect("kalimati.db") as con:
    df.to_sql("prices", con, if_exists="replace", index=False)

print("Rows:", len(df))
print("From", df["date"].min(), "to", df["date"].max())
print(df["unit"].unique())
df.to_csv("kalimati_prices.csv", index=False, encoding="utf-8-sig")
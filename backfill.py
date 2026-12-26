import io
import re
import sqlite3
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

TEST = False   # change to False after the test works
URL = "https://kalimatimarket.gov.np/price"
FOLDER = Path("data/daily")
FOLDER.mkdir(parents=True, exist_ok=True)

digits = str.maketrans("०१२३४५६७८९", "0123456789")
names = pd.read_csv("names.csv")
lookup = dict(zip(names["site_name"], names["commodity"]))


def clean(html):
    df = pd.read_html(io.StringIO(html))[0]
    if df.shape[1] != 5:
        return pd.DataFrame()
    df.columns = ["commodity", "unit", "min_price", "max_price", "avg_price"]
    for col in ["min_price", "max_price", "avg_price"]:
        df[col] = (df[col].astype(str).str.translate(digits).str.replace(",", "")
                   .str.extract(r"(\d+(?:\.\d+)?)", expand=False).astype(float))
    df = df.dropna()
    df["unit"] = df["unit"].str.replace(r"[.\s\u200c\u200d]", "", regex=True)
    df["unit"] = df["unit"].replace({"केजी": "KG", "दर्जन": "Dozen", "प्रतिगोटा": "Piece"})
    df["commodity"] = (df["commodity"].str.replace(r"[\u200c\u200d]", "", regex=True)
                       .str.strip().replace(lookup))
    return df.reset_index(drop=True)


session = requests.Session()   # keeps cookies, which the token needs
session.headers["User-Agent"] = "student-project"


def open_page():
    html = session.get(URL, timeout=30).text
    token = re.search(r'name="_token" value="([^"]+)"', html).group(1)
    return token, html


token, html = open_page()
latest = clean(html)

if TEST:
    days = ["2023-09-28", "2023-09-29", "2023-09-30"]
else:
    start = date(2023, 9, 29)
    days = [(start + timedelta(n)).isoformat()
            for n in range((date.today() - start).days)]

failures = 0
for day in days:
    path = FOLDER / f"{day}.csv"
    if path.exists():
        continue
    try:
        r = session.post(URL, data={"_token": token, "datePricing": day}, timeout=30)
        r.raise_for_status()
        df = clean(r.text)
        failures = 0
    except Exception as error:
        print(day, "failed:", error)
        failures += 1
        if failures >= 5:
            break
        time.sleep(10)
        token, _ = open_page()
        continue

    if df.empty:
        print(day, "no data")
    elif df.equals(latest):
        print("STOP: the site returned the latest prices for", day)
        break
    else:
        df.insert(0, "date", day)
        df.to_csv(path, index=False, encoding="utf-8-sig")
        print(day, len(df), "rows")

        if TEST and day == "2023-09-28":
            with sqlite3.connect("kalimati.db") as con:
                old = pd.read_sql("SELECT commodity, avg_price FROM prices "
                                  "WHERE date = '2023-09-28'", con)
            both = df.merge(old, on="commodity", suffixes=("_site", "_old"))
            same = (both["avg_price_site"] - both["avg_price_old"]).abs() < 0.01
            print("Matches old data:", same.sum(), "of", len(both))
    time.sleep(2)
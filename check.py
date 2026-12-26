import sqlite3
import pandas as pd

con = sqlite3.connect("kalimati.db")
df = pd.read_sql("SELECT date, commodity FROM prices", con)

old = set(df[df["date"] <= "2023-09-28"]["commodity"])
new = set(df[df["date"] > "2023-09-28"]["commodity"])

print("Only in new data:", sorted(new - old))
print("Only in old data:", sorted(old - new))
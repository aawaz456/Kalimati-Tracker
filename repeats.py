import pandas as pd

df = pd.read_csv("kalimati_prices.csv")
table = df.pivot_table(index="date", columns="commodity", values="avg_price")

# True when a day is exactly the same as the day before
same = table.fillna(-1).diff().eq(0).all(axis=1)

run = (~same).cumsum()
for _, days in table.groupby(run):
    if len(days) >= 5:
        print(days.index[0], "to", days.index[-1], "->", len(days), "identical days")
        
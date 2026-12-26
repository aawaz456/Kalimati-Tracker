import pandas as pd
import streamlit as st

st.set_page_config(page_title="Kalimati Prices", layout="wide")
st.title("Kalimati Market Prices")


@st.cache_data(ttl=600)
def load():
    return pd.read_csv("kalimati_prices.csv", parse_dates=["date"])


df = load()
items = sorted(df["commodity"].unique())
first = df["date"].min().date()
last = df["date"].max().date()


def prices_on(day):
    """Prices for the chosen day, or the closest earlier day with data."""
    found = df[df["date"] <= pd.Timestamp(day)]["date"].max()
    if found.date() != day:
        st.info(f"No data for {day}. Showing {found.date()}.")
    return df[df["date"] == found]


tab1, tab2, tab3 = st.tabs(["Prices on a date", "Price over time", "Compare two dates"])

with tab1:
    day = st.date_input("Date", last, min_value=first, max_value=last)
    search = st.text_input("Search a vegetable")
    table = prices_on(day)
    table = table[table["commodity"].str.contains(search, case=False, regex=False)]
    st.dataframe(table.drop(columns="date"), hide_index=True)

with tab2:
    chosen = st.multiselect("Vegetables", items, default=items[:1])
    one_year_ago = (df["date"].max() - pd.DateOffset(years=1)).date()
    start = st.date_input("From", max(first, one_year_ago), min_value=first, max_value=last)
    end = st.date_input("To", last, min_value=first, max_value=last)
    part = df[df["commodity"].isin(chosen)
              & df["date"].between(pd.Timestamp(start), pd.Timestamp(end))]
    if part.empty:
        st.warning("Pick at least one vegetable and a valid date range.")
    else:
        st.line_chart(part.pivot_table(index="date", columns="commodity",
                                       values="avg_price"), y_label="Rs")

with tab3:
    left, right = st.columns(2)
    day_a = left.date_input("First date", first, min_value=first, max_value=last)
    day_b = right.date_input("Second date", last, min_value=first, max_value=last)
    a = prices_on(day_a)[["commodity", "unit", "avg_price"]]
    b = prices_on(day_b)[["commodity", "unit", "avg_price"]]
    both = a.merge(b, on=["commodity", "unit"], suffixes=("_first", "_second"))
    both["change"] = both["avg_price_second"] - both["avg_price_first"]
    both["change_%"] = (both["change"] / both["avg_price_first"] * 100).round(1)
    st.dataframe(both, hide_index=True)
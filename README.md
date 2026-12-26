# Kalimati Tracker

Daily wholesale prices from the [Kalimati market](https://kalimatimarket.gov.np/price),
Kathmandu, combined with historical data from 2013 onwards.

## Features
- Daily price scraper
- Historical backfill
- Nepali to English cleaning
- Combined CSV file and SQLite database
- Daily automation with GitHub Actions

## Built with
Python, requests, pandas, lxml, SQLite, GitHub Actions

## Getting started

### 1. Clone the repository
```bash
git clone https://github.com/aawaz456/Kalimati-Tracker.git
cd Kalimati-Tracker
```

### 2. Create a virtual environment
```bash
python -m venv .venv
```

Activate it on macOS or Linux:
```bash
source .venv/bin/activate
```

On Windows:
```bash
.venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Scrape current prices
```bash
python scraper.py
```

### 5. Combine all data
```bash
python combine.py
```
This creates `kalimati_prices.csv` and `kalimati.db`.


## Historical data collection
Fetch missing dates from 29 September 2023 to yesterday:
```bash
python backfill.py
```
Dates already saved are skipped. Fetching many dates takes a long time.

### Open the dashboard
```bash
python combine.py
streamlit run app.py
```
View prices on any date, graph several vegetables over time and compare two dates.

import os
from pathlib import Path
from dotenv import load_dotenv
from entsoe import EntsoePandasClient
import pandas as pd
from statsmodels.sandbox.panel.correlation_structures import yule_walker_acov

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
TZ = "Europe/Prague"

def get_client():
    """Returns and ENTSOE client created by our API key"""
    load_dotenv()
    return EntsoePandasClient(api_key = os.getenv("ENTSOE_API_KEY"))

def download_prices(country_code: str, start: str, end: str) -> pd.Series:
    """Dowload electricty prices from ENTSOE, end is exlusive(cuts of the first hour of the next day)"""
    start,end = pd.Timestamp(start,tz = TZ),pd.Timestamp(end, tz = TZ)
    prices = get_client().query_day_ahead_prices(country_code=country_code, start=start, end=end)
    prices = prices[prices.index < end] #API includes the last hour(the first hour of the next day)
    return prices.rename("price_eur_mwh")

def save_raw(series: pd.Series, filename: str) -> None:
    """Save a Series to data/raw/ as parquet."""
    series.to_frame().to_parquet(RAW_DIR / filename)

def price_filename(country_code: str, year: int) -> str:
    return f"prices_{country_code}_{year}.parquet"

if __name__ == "__main__":

    for year in range(2015,2025):
        start = f"{year}-01-01"
        end = f"{year + 1}-01-01"
        filename = price_filename(country_code="CZ", year=year)

        path = RAW_DIR / filename
        if path.exists():
            print(f"Skipping {filename}")
        else:
            prices = download_prices(country_code="CZ", start=start, end=end)
            save_raw(prices, filename)
            print(f"{filename} has been saved with: {len(prices)} rows" )

    prices = download_prices(country_code="CZ", start= "2025-01-01", end= "2026-01-01")
    save_raw(prices, price_filename(country_code="CZ", year= 2025))
    print(f"{price_filename(country_code="CZ", year= 2025)} has been saved with: {len(prices)} rows")

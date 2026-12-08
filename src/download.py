import os
from pathlib import Path
from dotenv import load_dotenv
from entsoe import EntsoePandasClient
import pandas as pd
from numpy.ma.core import append

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
TZ = "Europe/Prague"

DATASETS = {
        "load": "query_load_forecast",
        "wind_solar": "query_wind_and_solar_forecast",
    }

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

def download_forecast(dataset: str,country_code: str, start: str, end: str) -> pd.DataFrame:
    """Downloads the load or the solar/wind forecast from "ENTSO-E using a dictionary.End is exclusive"""
    start, end = pd.Timestamp(start, tz=TZ), pd.Timestamp(end, tz=TZ)
    method = getattr(get_client(), DATASETS[dataset])
    forecast = method(country_code=country_code, start=start, end=end)
    forecast = forecast.tz_convert(TZ)
    forecast = forecast[forecast.index < end]
    return forecast

def save_raw(data: pd.Series|pd.DataFrame, filename: str) -> None:
    """Save a Series or a Dataframe to data/raw/ as parquet."""
    if isinstance(data, pd.Series):
        data.to_frame().to_parquet(RAW_DIR / filename)
    else:
        data.to_parquet(RAW_DIR / filename)

def raw_filename(dataset: str,country_code: str, year: int) -> str:
    """Returns the filename for a given dataset and country code"""
    return f"{dataset}_{country_code}_{year}.parquet"

def price_filename(country_code: str, year: int) -> str:
    """Returns the filename for a price dataset and country code"""
    return raw_filename("prices", country_code, year)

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

    filename = price_filename(country_code="CZ", year=2025)
    path = RAW_DIR / filename
    if path.exists():
        print(f"Skipping {filename}")
    else:
        prices = download_prices(country_code="CZ", start= "2025-01-01", end= "2026-01-01")
        save_raw(prices, filename)
        print(f"{filename} has been saved with: {len(prices)} rows")

    COMBOS = [("load","CZ"),("load","DE"),("wind_solar","CZ"),("wind_solar","DE")]
    failures = []

    for dataset,country in COMBOS:
        print(dataset,country)
        for year in range(2015, 2026):
            start = f"{year}-01-01"
            end = f"{year + 1}-01-01"
            filename = raw_filename(dataset = dataset,country_code = country,year = year)

            path = RAW_DIR / filename
            if path.exists():
                print(f"Skipping {filename}")
            else:
                try:
                    forecast = download_forecast(dataset = dataset,country_code = country, start = start, end = end)
                    save_raw(forecast, filename)
                    print(f"{filename} has been saved with: {len(forecast)} rows")
                except Exception as e:
                    print(f"{filename} had an error:{e}")
                    failures.append(filename)
    print(failures)
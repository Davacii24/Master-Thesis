import os
from pathlib import Path
from dotenv import load_dotenv
from entsoe import EntsoePandasClient
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

def get_client():
    load_dotenv()
    token = os.getenv("ENTSOE_API_KEY")
    client = EntsoePandasClient(api_key=token)
    return client


def download_prices(country_code,start, end):

    start = pd.Timestamp(start,tz = "Europe/Prague")
    end = pd.Timestamp(end,tz = "Europe/Prague")
    client = get_client()
    prices = client.query_day_ahead_prices(country_code=country_code, start=start, end=end)
    prices = prices[prices.index < end]
    prices.name = "price_eur_mwh"

    return prices

def save_raw(series,path):
    folder = RAW_DIR / path
    df = series.to_frame()
    df.to_parquet(folder)


if __name__ == "__main__":

    prices = download_prices("CZ", "2024-03-01", "2024-04-01")
    save_raw(prices,"prices_CZ_2024-03.parquet")


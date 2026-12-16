import pandas as pd
from src.download import TZ, RAW_DIR, ROOT

def to_hourly(series: pd.Series) -> pd.Series:
    """Resamples the 15 minutes series into hourly series,averaging the values."""
    return series.resample("h").mean()

def year_hours(year:int) -> pd.DatetimeIndex:
    """Creates all hourly timestamps for a given year and returns it as a pd.DatetimeIndex"""
    return pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="h", tz=TZ, inclusive="left")

def find_missing_hours(data: pd.DataFrame, year: int) -> pd.DatetimeIndex:
    """Returns the hours that are missing or NaN in the given year"""
    aligned = to_hourly(data).reindex(year_hours(year)) # in case there is row that is completly missing
    missing_mask = aligned.isna().any(axis = 1)
    missing_hours = aligned.index[missing_mask]
    return missing_hours

def load_series(dataset: str, country_code: str) -> pd.Series:
    """Load yearly parquet files and then join them in a hourly table"""
    files = sorted(RAW_DIR.glob(f"{dataset}_{country_code}_*.parquet"))
    combined = pd.concat([pd.read_parquet(file) for file in files])
    return to_hourly(combined)

def fill_from_last_week(data: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values with the value from the same hour one week (168 h) earlier."""
    last_week = data.shift(168)
    return data.fillna(last_week)

def fill_night_with_zero(data: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values with 0, after checking they are all at night."""
    missing_hour_rows_mask = data.isna().any(axis = 1)
    missing_hour_timestamps = data.index[missing_hour_rows_mask]
    hours  = missing_hour_timestamps.hour
    mask = (hours < 6) | (hours >= 18)
    assert mask.all(),"missing values during daylight: can't fill with 0"
    return data.fillna(0)

def build_dataset() -> pd.DataFrame:
    """Creates one merged table from all the data"""
    price = load_series("prices", "CZ").rename(columns={"price_eur_mwh": "price"})

    load_cz = fill_from_last_week(load_series("load", "CZ")).rename(
        columns={"Forecasted Load": "load_cz"})

    load_de = load_series("load", "DE").rename(columns={"Forecasted Load": "load_de"})


    solar_cz = fill_night_with_zero(load_series("wind_solar", "CZ")).rename(
        columns={"Solar": "solar_cz"})

    ws_de = load_series("wind_solar", "DE").rename(columns={
        "Solar": "solar_de",
        "Wind Onshore": "wind_on_de",
        "Wind Offshore": "wind_off_de",
    })

    merged = pd.concat([price,load_cz,load_de,solar_cz,ws_de], axis = 1).loc["2015-01-05":]
    assert merged.isna().sum().sum() == 0, f"NaN left:\n{merged.isna().sum()}"
    return merged

if __name__ == "__main__":

    TABLES_DIR = ROOT / "results" / "tables"
    gap_rows = []
    stat_rows = []
    for path in RAW_DIR.glob("*.parquet"):
        print(path.name)

        year = int(path.stem.split("_")[-1])

        data = pd.read_parquet(path)
        missing_hours = find_missing_hours(data, year)
        gap_rows.append({"file": path.name, "missing":
            len(missing_hours),"first_missing": missing_hours[0] if len(missing_hours) > 0 else None})


        for column in data.columns:
            if column == "Solar":
                mask = (data.index.hour.isin(range(10,15))) & (data.index.month.isin(range(4,10))) & (data[column] == 0)
                midday_zeros = mask.sum()
            else:
                midday_zeros = None

            stat_rows.append({  "file": path.name,
                                "column": column,
                                "row": len(data[column]),
                                "min": data[column].min(),
                                "max": data[column].max(),
                                "zeros": (data[column] == 0).sum(),
                                "zero_share":round((data[column] == 0).mean(),3),
                                "midday_zeros": midday_zeros})



    gap_report = pd.DataFrame(gap_rows)
    stat_report = pd.DataFrame(stat_rows)

    print("=== Files with gaps ===")
    print(gap_report[gap_report["missing"] > 0].to_string())

    print("\n=== Plausibility ===")
    print(stat_report.to_string())

    gap_report.to_csv(TABLES_DIR / "gap_report.csv", index=False)
    stat_report.to_csv(TABLES_DIR / "stat_report.csv", index=False)

    load_cz = load_series("load", "CZ")
    print(len(load_cz))
    print(load_cz.index[0], load_cz.index[-1])
    print(load_cz.isna().sum())
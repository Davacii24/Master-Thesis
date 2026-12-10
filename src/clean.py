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
    aligned = to_hourly(data).reindex(year_hours(year))
    missing_mask = aligned.isna().any(axis = 1)
    missing_hours = aligned.index[missing_mask]
    return missing_hours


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

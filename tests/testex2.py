from src.download import download_prices
import pandas as pd
from src.download import RAW_DIR

df = pd.read_parquet(RAW_DIR / "prices_CZ_2025.parquet")
print(df.head())

print(df.index.to_series().diff().value_counts())
print(df.loc["2025-09-30 22:00":"2025-10-01 02:00"])

from src.clean import to_hourly

hourly = to_hourly(df["price_eur_mwh"])

assert len(hourly) == 8760, f"expected 8760 hours, got {len(hourly)}"
assert hourly.notna().all(), "there are NaNs: did resampling create empty hours?"
# hourly part unchanged:
assert hourly.loc["2025-09-30 23:00"].item() == 91.39
# first 15-min hour = mean of its four quarters (97.21, 88.10, 78.98, 77.95):
assert abs(hourly.loc["2025-10-01 00:00"].item() - 85.56) < 0.01
print("Step 2.5 passed!")

day = hourly.loc["2025-10-26"]
print(len(day))
print(day.loc["2025-10-26 01:00":"2025-10-26 03:00"])
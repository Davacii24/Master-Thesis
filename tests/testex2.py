from src.download import raw_filename, price_filename, save_raw, RAW_DIR
import pandas as pd

assert raw_filename("load", "CZ", 2016) == "load_CZ_2016.parquet"
assert raw_filename("wind_solar", "DE", 2024) == "wind_solar_DE_2024.parquet"
assert price_filename("CZ", 2016) == "prices_CZ_2016.parquet"

df = pd.DataFrame({"x": [1, 2]})
save_raw(df, "_test.parquet")
assert (RAW_DIR / "_test.parquet").exists()
(RAW_DIR / "_test.parquet").unlink()      # delete the test file again
print("Step 3.5 passed!")
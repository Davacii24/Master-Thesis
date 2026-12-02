"""
Exercise 1 tests: your first API call.

Run from the project root:

    python tests/test_ex1.py

This calls YOUR functions in src/download.py (one small API request),
then checks the result and the file you saved.
"""
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd

results = []


def check(name, fn, hint):
    """Run one check; never crash the whole test file."""
    try:
        ok = bool(fn())
        err = None
    except Exception as e:  # report instead of crashing
        ok = False
        err = f"{type(e).__name__}: {e}"
    results.append((name, ok, hint, err))
    return ok


# ---------------------------------------------------------------- import
try:
    from src import download as d
except Exception:
    print("FAIL  Could not import src/download.py")
    traceback.print_exc()
    sys.exit(1)

PRAGUE = "Europe/Prague"

# ---------------------------------------------------------------- Part A
check(
    "A1  get_client() exists",
    lambda: callable(getattr(d, "get_client", None)),
    "Define a function get_client() in src/download.py.",
)

client = None
try:
    client = d.get_client()
except Exception:
    pass

check(
    "A2  get_client() returns an ENTSO-E client",
    lambda: client is not None and hasattr(client, "query_day_ahead_prices"),
    "Load the token from .env, then build the pandas client from the entsoe package with it.",
)

# ---------------------------------------------------------------- Part B
check(
    "B1  download_prices() exists",
    lambda: callable(getattr(d, "download_prices", None)),
    "Define download_prices(country_code, start, end) in src/download.py.",
)

s = None
try:
    s = d.download_prices("CZ", "2024-03-01", "2024-04-01")
except Exception as e:
    results.append(("B2  download_prices('CZ', '2024-03-01', '2024-04-01') runs",
                    False, "Read the error below and fix your function.",
                    f"{type(e).__name__}: {e}"))

if s is not None:
    check(
        "B2  returns a pandas Series",
        lambda: isinstance(s, pd.Series),
        "If you got a DataFrame, think about how to pick out the one price column.",
    )
    check(
        "B3  Series is named 'price_eur_mwh'",
        lambda: s.name == "price_eur_mwh",
        "A Series has a .name attribute you can set.",
    )
    check(
        "B4  index is in Prague local time",
        lambda: str(s.index.tz) == PRAGUE,
        "ENTSO-E data comes back in some timezone. Look up how pandas converts a tz-aware index.",
    )
    check(
        "B5  first timestamp is 2024-03-01 00:00 (Prague)",
        lambda: s.index[0] == pd.Timestamp("2024-03-01 00:00", tz=PRAGUE),
        "How do you tell the client which timezone your start/end dates are in?",
    )
    check(
        "B6  last timestamp is 2024-03-31 23:00 (Prague)",
        lambda: s.index[-1] == pd.Timestamp("2024-03-31 23:00", tz=PRAGUE),
        "Is your end date inclusive or exclusive? Check what the API gave you at the very end.",
    )
    check(
        "B7  exactly 743 hourly values",
        lambda: len(s) == 743,
        "31 days x 24 hours = 744... but something special happens on the last Sunday of March.",
    )
    check(
        "B8  no duplicate timestamps",
        lambda: not s.index.duplicated().any(),
        "Find which timestamps repeat, then think about why.",
    )
    check(
        "B9  no missing values",
        lambda: s.notna().all(),
        "Where are the NaNs? Print them before deciding what to do.",
    )
    check(
        "B10 prices are within the market limits (-500 to 4000 EUR/MWh)",
        lambda: s.between(-500, 4000).all(),
        "Values outside the SDAC price limits mean a units or parsing problem.",
    )

# ---------------------------------------------------------------- Part C
raw_file = ROOT / "data" / "raw" / "prices_CZ_2024-03.parquet"
check(
    "C1  raw file saved to data/raw/prices_CZ_2024-03.parquet",
    lambda: raw_file.exists(),
    "Run your download script so it saves the file (make save_raw() do the writing).",
)
if raw_file.exists() and s is not None:
    back = pd.read_parquet(raw_file)
    check(
        "C2  saved file reloads with the same 743 values",
        lambda: len(back) == 743 and (back.iloc[:, 0].values == s.values).all(),
        "Fix the B checks first, then re-run your script so the file is rewritten. "
        "(Also: parquet stores tables, not Series. What turns a Series into a one-column table?)",
    )
    check(
        "C3  saved file keeps the Prague timezone",
        lambda: str(back.index.tz) == PRAGUE,
        "Did you save the index? Did you convert the timezone before saving?",
    )

# ---------------------------------------------------------------- report
print()
passed = 0
for name, ok, hint, err in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print(f"        -> hint: {hint}")
        if err:
            print(f"        -> error: {err}")
    passed += ok
print(f"\n{passed}/{len(results)} checks passed.")
if passed == len(results):
    print("Exercise 1 complete! Commit it: git add . ; git commit -m \"Exercise 1\" ; git push")
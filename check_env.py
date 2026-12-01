"""
Exercise 0 checker: run this from your project root:

    python check_env.py

It only checks your setup. It never prints your token.
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
results = []


def check(name, condition, hint):
    results.append((name, bool(condition), hint))


# 1. Python version
check(
    "Python 3.11 or newer",
    sys.version_info >= (3, 11),
    f"You are running {sys.version.split()[0]}. Create the venv with a newer Python.",
)

# 2. Running inside a virtual environment
check(
    "Running inside a virtual environment",
    sys.prefix != getattr(sys, "base_prefix", sys.prefix) or "CONDA_PREFIX" in os.environ,
    "Activate your venv/conda env before running this script.",
)

# 3. Packages
for pkg in ["pandas", "numpy", "pyarrow", "entsoe", "matplotlib", "statsmodels", "dotenv"]:
    try:
        importlib.import_module(pkg)
        ok = True
    except ImportError:
        ok = False
    pip_name = {"entsoe": "entsoe-py", "dotenv": "python-dotenv"}.get(pkg, pkg)
    check(f"Package '{pkg}' importable", ok, f"Install it: pip install {pip_name}")

# 4. Folder layout
for folder in ["data/raw", "data/processed", "src", "notebooks"]:
    check(
        f"Folder '{folder}/' exists",
        (ROOT / folder).is_dir(),
        f"Create it inside your project root ({ROOT}).",
    )

# 5. Git repo
check(
    "Project is a git repository",
    (ROOT / ".git").is_dir(),
    "Run 'git init' in the project root.",
)

# 6. .env exists and holds the token under the expected name
env_path = ROOT / ".env"
token = None
if env_path.exists():
    try:
        from dotenv import dotenv_values
        token = dotenv_values(env_path).get("ENTSOE_API_KEY")
    except ImportError:
        pass
check(".env file exists", env_path.exists(), "Create a file named exactly '.env' in the project root.")
check(
    ".env contains ENTSOE_API_KEY",
    token,
    "Add a line of the form NAME=value. The checker expects the name ENTSOE_API_KEY.",
)
check(
    "Token looks like a token (no quotes/spaces, ~36 chars)",
    token and " " not in token and not token.startswith(("'", '"')) and len(token) >= 30,
    "Paste the raw token without quotes or spaces.",
)

# 7. .env is ignored by git (the important one!)
ignored = False
if (ROOT / ".git").is_dir():
    r = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=ROOT)
    ignored = r.returncode == 0
check(
    ".env is ignored by git",
    ignored,
    "Hint: git reads a special file listing paths it should never track.",
)

# 8. Raw data folder: ignored too (raw downloads don't belong in git)
raw_ignored = False
if (ROOT / ".git").is_dir() and (ROOT / "data/raw").is_dir():
    probe = ROOT / "data/raw/_probe.tmp"
    probe.touch()
    r = subprocess.run(["git", "check-ignore", "-q", str(probe)], cwd=ROOT)
    raw_ignored = r.returncode == 0
    probe.unlink()
check(
    "data/ folder is ignored by git (bonus)",
    raw_ignored,
    "Bonus: large data files shouldn't be committed. Same file as the .env hint.",
)

# ---- report ----
print()
passed = 0
for name, ok, hint in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print(f"        -> {hint}")
    passed += ok
print(f"\n{passed}/{len(results)} checks passed.")
if passed == len(results):
    print("Exercise 0 complete. You're ready for Exercise 1: your first API call.")
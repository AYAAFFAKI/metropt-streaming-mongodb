"""Clean the MetroPT-3 CSV and write a data quality report.

Paths come from .env (RAW_CSV_PATH, CLEAN_CSV_PATH, QUALITY_REPORT_PATH),
resolved from the repository root, so the script can be run from any folder.
A command-line option overrides the .env value. Without .env the defaults are:
Input : data/raw/MetroPT3(AirCompressor).csv   (see data/raw/README.md)
Output: data/processed/metropt3_clean.csv      (not tracked by git)
        results/data_quality_report.json       (measured numbers)

What this script does and does not do:
- drops the `Unnamed: 0` column (original 1 Hz row index, kept only in the report)
- renames `timestamp` to `ts` and adds `machine_id` (both match the shard key)
- keeps every sensor column name exactly as in the source, typos included
- does NOT interpolate, fill or resample: gaps stay gaps
"""

import argparse
import hashlib
import json
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env")  # does nothing if the file is missing

EXPECTED_SHA256 = "db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24"
GAP_THRESHOLD_S = 3600  # a "gap" is a step longer than one hour


def path_from_env(name: str, default: str) -> str:
    """Path from the environment, made absolute from the repository root."""
    path = Path(os.getenv(name, default))
    return str(path if path.is_absolute() else REPO_ROOT / path)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def build_report(df: pd.DataFrame, sha256: str) -> dict:
    ts = pd.to_datetime(df["timestamp"])
    steps = ts.diff().dt.total_seconds().dropna()
    gaps = steps[steps > GAP_THRESHOLD_S]
    index_steps = df["Unnamed: 0"].diff().dropna()
    sensor_cols = [c for c in df.columns if c not in ("timestamp", "Unnamed: 0")]
    return {
        "input_sha256": sha256,
        "input_sha256_matches_documented": sha256 == EXPECTED_SHA256,
        "rows": int(len(df)),
        "sensor_columns": sensor_cols,
        "first_timestamp": str(ts.min()),
        "last_timestamp": str(ts.max()),
        "timestamps_sorted": bool(ts.is_monotonic_increasing),
        "duplicate_timestamps": int(ts.duplicated().sum()),
        "nan_cells": int(df.isna().sum().sum()),
        "step_seconds_counts_le_60": {
            str(int(k)): int(v)
            for k, v in steps[steps <= 60].value_counts().sort_index().items()
        },
        "share_of_steps_exactly_10s": round(float((steps == 10).mean()), 4),
        "gaps_over_1h": int(len(gaps)),
        "largest_gap_hours": round(float(gaps.max()) / 3600, 2) if len(gaps) else 0.0,
        "unnamed0_min": int(df["Unnamed: 0"].min()),
        "unnamed0_max": int(df["Unnamed: 0"].max()),
        "unnamed0_step_always_10": bool((index_steps == 10).all()),
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input", default=path_from_env(
        "RAW_CSV_PATH", "data/raw/MetroPT3(AirCompressor).csv"))
    p.add_argument("--output", default=path_from_env(
        "CLEAN_CSV_PATH", "data/processed/metropt3_clean.csv"))
    p.add_argument("--report", default=path_from_env(
        "QUALITY_REPORT_PATH", "results/data_quality_report.json"))
    p.add_argument("--machine-id", default="METRO-01",
                   help="Identifier we assign: the source file has none.")
    args = p.parse_args()

    src, out, rep = Path(args.input), Path(args.output), Path(args.report)
    if not src.exists():
        raise SystemExit(f"Input file not found: {src}")

    sha = sha256_of(src)
    if sha != EXPECTED_SHA256:
        print("WARNING: SHA-256 differs from the value in data/raw/README.md. "
              "The numbers in docs/data_quality.md may not apply.")

    df = pd.read_csv(src)
    report = build_report(df, sha)

    clean = df.drop(columns=["Unnamed: 0"]).rename(columns={"timestamp": "ts"})
    clean.insert(0, "machine_id", args.machine_id)
    # Naive timestamps are kept as written: the source gives no timezone.
    clean["ts"] = pd.to_datetime(clean["ts"]).dt.strftime("%Y-%m-%d %H:%M:%S")

    out.parent.mkdir(parents=True, exist_ok=True)
    rep.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(out, index=False)
    report["output_rows"] = int(len(clean))
    report["machine_id_assigned"] = args.machine_id
    rep.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {len(clean):,} rows to {out}")
    print(f"Wrote report to {rep}")
    print(f"Gaps over 1 h: {report['gaps_over_1h']}, "
          f"largest: {report['largest_gap_hours']} h")


if __name__ == "__main__":
    main()
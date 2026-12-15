"""Convert SINERT Excel exports temporarily, then run the CSV consolidation pipeline."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "SINERT_DATA_CONCENTRATOR"
JAVASCRIPT_PIPELINE = ROOT / "phase1_sinert.js"
REQUIRED_COLUMNS = (
    "Date",
    "Time",
    "EM_VIRTUAL kWh (kWh) [ABS]",
    "EM_VIRTUAL kvarh (kvarh) [ABS]",
    "EM_VIRTUAL kW dmd (kW) [MAX]",
    "EM_VIRTUAL kVA dmd (kVA) [MAX]",
)


def normalize_header(value: object) -> str:
    return re.sub(r"\s+\d+$", "", str(value)).strip()


def convert_workbook(source: Path, destination: Path) -> None:
    frame = pd.read_excel(
        source,
        usecols=lambda column: normalize_header(column) in REQUIRED_COLUMNS,
        na_values=["---"],
    )
    matching_columns = {}
    for column in frame.columns:
        normalized = normalize_header(column)
        if normalized in REQUIRED_COLUMNS and normalized not in matching_columns:
            matching_columns[normalized] = column

    missing = [column for column in REQUIRED_COLUMNS if column not in matching_columns]
    if missing:
        raise ValueError(f"{source}: required columns missing: {', '.join(missing)}")

    frame = frame[[matching_columns[column] for column in REQUIRED_COLUMNS]].copy()
    frame.columns = REQUIRED_COLUMNS
    dates = pd.to_datetime(frame["Date"], errors="coerce")
    frame["Date"] = dates.dt.strftime("%d-%m-%Y").fillna("")
    times = pd.to_timedelta(frame["Time"].astype(str), errors="coerce")
    frame["Time"] = times.map(
        lambda value: ""
        if pd.isna(value)
        else f"{int(value.total_seconds()) % 86400 // 3600:02}:"
        f"{int(value.total_seconds()) % 3600 // 60:02}:"
        f"{int(value.total_seconds()) % 60:02}"
    )
    for column in REQUIRED_COLUMNS[2:]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, sep=";", index=False, na_rep="---", lineterminator="\n")


def main() -> None:
    if not SOURCE.is_dir():
        raise FileNotFoundError(f"SINERT source directory not found: {SOURCE}")
    workbooks = sorted(SOURCE.rglob("*.xlsx"))

    with tempfile.TemporaryDirectory(prefix="sinert-xlsx-") as temporary_directory:
        temporary_root = Path(temporary_directory)
        for workbook in workbooks:
            relative_path = workbook.relative_to(SOURCE).with_suffix(".csv")
            convert_workbook(workbook, temporary_root / relative_path)

        environment = os.environ.copy()
        environment["SINERT_EXTRA_SOURCE"] = str(temporary_root)
        subprocess.run(
            ["node", str(JAVASCRIPT_PIPELINE)],
            cwd=ROOT,
            env=environment,
            check=True,
        )


if __name__ == "__main__":
    main()

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import yaml


@dataclass
class ValidationResult:
    filename: str
    status: str
    average_power: Optional[float] = None
    errors: List[str] = field(default_factory=list)

    def status_label(self) -> str:
        return self.status.upper()


def load_config(path: Path) -> Dict[str, Any]:
    """Load validation configuration from a YAML file."""
    if not path.exists():
        raise FileNotFoundError(f"Configuration file '{path}' not found.")

    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    if "required_columns" not in data:
        raise ValueError("Configuration must define 'required_columns'.")

    thresholds = data.setdefault("thresholds", {})
    thresholds.setdefault("min_rows", 0)
    return data


def generate_dummy_data(data_dir: Path, config: Dict[str, Any], rows: int = 120) -> list[Path]:
    """Create 4 valid and 1 invalid CSV files filled with random data."""
    data_dir.mkdir(parents=True, exist_ok=True)
    created_files: list[Path] = []
    required_columns = config["required_columns"]

    base_time = datetime.now().replace(second=0, microsecond=0)

    def make_row(timestamp: datetime) -> dict[str, float | str]:
        return {
            "Timestamp": timestamp.isoformat(),
            "WindSpeed": round(random.uniform(4.0, 25.0), 2),
            "RotorSpeed": round(random.uniform(5.0, 16.0), 2),
            "PowerOutput": round(random.uniform(0.0, 5000.0), 2),
        }

    for idx in range(4):
        timestamps = (base_time + timedelta(minutes=i) for i in range(rows))
        rows_data = [make_row(ts) for ts in timestamps]
        df = pd.DataFrame(rows_data, columns=required_columns)
        file_path = data_dir / f"turbine_valid_{idx + 1}.csv"
        df.to_csv(file_path, index=False)
        created_files.append(file_path)

    # Invalid file missing PowerOutput column
    timestamps = (base_time + timedelta(minutes=i) for i in range(rows))
    rows_data = [
        {
            "Timestamp": ts.isoformat(),
            "WindSpeed": round(random.uniform(4.0, 25.0), 2),
            "RotorSpeed": round(random.uniform(5.0, 16.0), 2),
            # Intentionally omit PowerOutput
        }
        for ts in timestamps
    ]
    invalid_df = pd.DataFrame(rows_data, columns=required_columns[:-1])
    invalid_path = data_dir / "turbine_invalid_missing_power.csv"
    invalid_df.to_csv(invalid_path, index=False)
    created_files.append(invalid_path)

    return created_files


def validate_folder(folder: Path, config: Dict[str, Any]) -> list[ValidationResult]:
    """Run validation on every CSV file within the folder."""
    if not folder.exists():
        raise FileNotFoundError(f"Folder '{folder}' does not exist.")

    csv_files = sorted(folder.glob("*.csv"))
    results: list[ValidationResult] = []
    required_columns = config.get("required_columns", [])
    min_rows = config.get("thresholds", {}).get("min_rows", 0)

    if not csv_files:
        return results

    for csv_file in csv_files:
        result = ValidationResult(filename=csv_file.name, status="FAIL")
        try:
            df = pd.read_csv(csv_file)
        except Exception as exc:
            result.errors.append(f"Unable to read file: {exc}")
            results.append(result)
            continue

        if len(df) < min_rows:
            result.errors.append(f"Row count {len(df)} below minimum {min_rows}.")
            results.append(result)
            continue

        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            result.errors.append(f"Missing columns: {', '.join(missing_columns)}")
            results.append(result)
            continue

        if df[required_columns].isnull().any().any():
            result.errors.append("Null or empty values detected.")
            results.append(result)
            continue

        result.status = "PASS"
        result.average_power = float(df["PowerOutput"].mean())
        results.append(result)

    return results


def results_to_dataframe(results: list[ValidationResult]) -> pd.DataFrame:
    """Convert validation results to a DataFrame for export."""
    records = []
    for result in results:
        records.append(
            {
                "filename": result.filename,
                "status": result.status_label(),
                "average_power": result.average_power,
                "errors": "; ".join(result.errors) if result.errors else "",
            }
        )
    return pd.DataFrame.from_records(
        records, columns=["filename", "status", "average_power", "errors"]
    )



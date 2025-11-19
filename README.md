# AeroAudit

**AeroAudit** is a robust, Typer-based CLI tool designed for generating and validating R&D wind turbine simulation datasets. It automates data integrity checks and provides structured reporting for engineering workflows.

## 🚀 Features

* **Automated Validation:** Checks for missing columns and null values across batch CSVs.
* **Configurable Rules:** Validation logic (columns, thresholds) is defined in `rules.yaml`, not hardcoded.
* **Data Export:** Exports validation results to **JSON** or **CSV** for downstream analysis.
* **Rich Reporting:** Beautiful terminal output with status indicators and aggregated statistics (Avg Power).

## 📦 Requirements

- Python 3.10+
- `pip install -r requirements.txt`

## 🛠️ Installation & Setup

```bash
# 1. Create a virtual environment (recommended)
python -m venv .venv

# Windows:
.venv\Scripts\activate

# Mac/Linux:
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
```

## 💻 Usage

### 1. Generate Dummy Data

Creates 5 test datasets (4 valid, 1 invalid) using the rules defined in your configuration file.

```bash
python main.py generate-data --dest ./data
```

### 2. Run Validation (Basic)

Scans the folder and prints a report to the console.

```bash
python main.py validate ./data
```

### 3. Run Validation (Advanced)

Validate using a custom config file and export the results to JSON for reporting.

```bash
python main.py validate ./data --config ./rules.yaml --output results.json
```

## ⚙️ Configuration (`rules.yaml`)

You can modify the validation criteria without changing the code by editing `rules.yaml`:

```yaml
required_columns:
  - Timestamp
  - WindSpeed
  - RotorSpeed
  - PowerOutput

thresholds:
  min_rows: 10
```



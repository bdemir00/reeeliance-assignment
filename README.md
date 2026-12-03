# CDM ETL Pipeline

## Overview

A lightweight Python ETL pipeline that transforms raw customer and order data into a Common Data Model (CDM) structure, performs data quality checks and generates the corresponding `model.json` metadata file.

## Setup and Execution

**Requirements:** Python 3.14, Pandas 3.1.0

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline from the repository root:

```bash
python src/main.py
```

All required output directories are created automatically.

## Project Structure

```text
├── data/raw/        # Source CSV files
├── cdm_lakehouse/   # CSV outputs and model.json
├── diagrams/        # Architecture, mappings and ERD
├── logs/            # Execution and data logs
├── src/
│   ├── main.py      # Pipeline orchestration
│   ├── extract.py   # Data extraction
│   ├── transform.py # Data transformation
│   ├── load.py      # CSV export
│   └── manifest.py  # CDM metadata generation
├── .gitignore
├── requirements.txt
└── README.md
```

## Data Architecture

<p align="left">
  <img src="diagrams/ETL%20_Pipeline.png" width="850">
</p>

## Source-to-Target Mapping

### Customer → Contact

<p align="left">
  <img src="diagrams/Source_Target_Customer.png" width="550">
</p>

### Order → SalesOrder

<p align="left">
  <img src="diagrams/Source_Target_Order.png" width="550">
</p>

## Entity Relationship Diagram

<p align="left">
  <img src="diagrams/ERD.png" width="600">
</p>

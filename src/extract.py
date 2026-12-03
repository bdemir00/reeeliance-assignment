import pandas as pd
from pathlib import Path
import logging


def extract_csv(file_path: Path, required_columns: list[str]) -> pd.DataFrame:

    logging.info(f'Reading {file_path.name}')
    data = pd.read_csv(file_path, dtype=str)
    data.columns = data.columns.str.strip()
    missing_columns = set(required_columns) - set(data.columns)

    if missing_columns:
        raise ValueError(f'Missing columns in {file_path}: {missing_columns}')

    logging.info(f'Successfully extracted {len(data)} records from {file_path.name}')

    return data

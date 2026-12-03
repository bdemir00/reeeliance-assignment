import pandas as pd
from pathlib import Path
import logging


def load_csv(df: pd.DataFrame, file_path: Path) -> None:

    logging.info(f'Writing {file_path.name}')

    file_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path_or_buf=file_path, index=False, date_format='%Y-%m-%dT%H:%M:%SZ')

    logging.info(f'Successfully saved {len(df)} records to {file_path.name}')

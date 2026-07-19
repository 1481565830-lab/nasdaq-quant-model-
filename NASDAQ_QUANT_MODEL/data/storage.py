import sqlite3
from pathlib import Path

import pandas as pd


def save_frame(df: pd.DataFrame, database_path: Path, table_name: str) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        df.reset_index(names="date").to_sql(table_name, connection, if_exists="replace", index=False)


def load_frame(database_path: Path, table_name: str, date_column: str = "date") -> pd.DataFrame:
    with sqlite3.connect(database_path) as connection:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", connection, parse_dates=[date_column])
    return df.set_index(date_column).sort_index()

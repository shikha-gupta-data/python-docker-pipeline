
from pathlib import Path

import duckdb
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "data" / "raw" / "AEFS_requests_2025_11.csv"
DB_DIR = BASE_DIR / "data" / "processed"
DB_FILE = DB_DIR / "aravali.duckdb"


def load_month(csv_file, connection):
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_file}")

    month_data = pd.read_csv(
        csv_file,
        dtype=str,
        keep_default_na=False
    )

    rows_read = len(month_data)

    month_data["source_file"] = csv_file.name
    month_data["source_row_number"] = range(1, rows_read + 1)

    connection.register("incoming_data", month_data)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS raw_requests AS
        SELECT * FROM incoming_data WHERE 1 = 0
    """)

    rows_before = connection.execute("""
        SELECT COUNT(*)
        FROM raw_requests
        WHERE source_file = ?
    """, [csv_file.name]).fetchone()[0]

    connection.execute("""
        INSERT INTO raw_requests
        SELECT incoming_data.*
        FROM incoming_data
        WHERE NOT EXISTS (
            SELECT 1
            FROM raw_requests AS existing
            WHERE existing.source_file = incoming_data.source_file
              AND existing.source_row_number =
                  incoming_data.source_row_number
        )
    """)

    rows_loaded = connection.execute("""
        SELECT COUNT(*)
        FROM raw_requests
        WHERE source_file = ?
    """, [csv_file.name]).fetchone()[0]

    rows_added = rows_loaded - rows_before

    connection.execute("""
        CREATE TABLE IF NOT EXISTS run_log (
            run_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            source_file VARCHAR,
            rows_read BIGINT,
            rows_added BIGINT,
            total_rows_for_file BIGINT
        )
    """)

    connection.execute("""
        INSERT INTO run_log
        (source_file, rows_read, rows_added, total_rows_for_file)
        VALUES (?, ?, ?, ?)
    """, [csv_file.name, rows_read, rows_added, rows_loaded])

    connection.unregister("incoming_data")

    return rows_read, rows_added, rows_loaded


def main():
    print("================================")
    print("       DATA PIPELINE")
    print("================================")

    DB_DIR.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(DB_FILE)) as connection:
        rows_read, rows_added, total_rows = load_month(
            CSV_FILE, connection
        )

        print(f"Rows read from CSV: {rows_read}")
        print(f"Rows added in this run: {rows_added}")
        print(f"Total rows stored: {total_rows}")

    print("Pipeline execution completed successfully!")


if __name__ == "__main__":
    main()
    
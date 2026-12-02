
from pathlib import Path

import duckdb

from pipeline import load_month


def test_repeat_load_does_not_duplicate_rows(tmp_path):
    csv_file = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "raw"
        / "AEFS_requests_2025_11.csv"
    )

    assert csv_file.exists(), "November CSV file not found"

    db_file = tmp_path / "test_pipeline.duckdb"

    with duckdb.connect(str(db_file)) as connection:
        first_run = load_month(csv_file, connection)
        second_run = load_month(csv_file, connection)

        assert first_run[0] == first_run[1]
        assert first_run[1] == first_run[2]

        assert second_run[0] == first_run[0]
        assert second_run[1] == 0
        assert second_run[2] == first_run[2]

        run_count = connection.execute(
            "SELECT COUNT(*) FROM run_log"
        ).fetchone()[0]

        assert run_count == 2

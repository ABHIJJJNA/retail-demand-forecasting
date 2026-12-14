"""Run a SQL file against the local bronze layer using DuckDB.

Run from the project root:
    uv run python scripts/query.py infra/sql/02_explore_bronze.sql
"""

import argparse
import logging
from pathlib import Path

import duckdb

from demand_forecast.utils.config import PROJECT_ROOT

logger = logging.getLogger(__name__)

VIEWS_SQL = PROJECT_ROOT / "infra" / "sql" / "01_bronze_views.sql"


def split_statements(sql: str) -> list[str]:
    """Split a SQL file into individual statements on ';'."""
    return [stmt.strip() for stmt in sql.split(";") if stmt.strip()]


def run_file(con: duckdb.DuckDBPyConnection, path: Path, show: bool) -> None:
    """Run every statement in a SQL file, optionally printing results.
    The 'path.read_text()' ==> Reads a whole file into one string (a Path method)."""
    for statement in split_statements(path.read_text()):
        result = con.sql(statement)
        """result is not None ==> CREATE VIEW statements return nothing (None); only SELECT queries return results to show"""
        if show and result is not None:
            logger.info("Query:\n%s", statement)
            result.show()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    parser = argparse.ArgumentParser(description="Run a SQL file on the bronze layer.")
    """the script expects one argument"""
    parser.add_argument("sql_file", type=Path, help="Path to a .sql file")
    args = parser.parse_args()

    con = duckdb.connect()
    run_file(con, VIEWS_SQL, show=False)
    run_file(con, args.sql_file, show=True)
    con.close()


if __name__ == "__main__":
    main()

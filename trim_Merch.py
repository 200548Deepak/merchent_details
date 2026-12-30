import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
BASE_DIR = Path(__file__).resolve().parent
RECENT_DB_PATH = BASE_DIR / "merchent_details_recent.db"
RETENTION_DAYS = 90
TABLES = ("user_info", "sell_ads", "buy_ads")


def get_cutoff_date(days: int = RETENTION_DAYS) -> str:
    return (datetime.now(IST) - timedelta(days=days)).strftime("%Y-%m-%d")


def trim_recent_db(db_path: Path = RECENT_DB_PATH, days: int = RETENTION_DAYS) -> dict[str, int]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")

    cutoff_date = get_cutoff_date(days)
    deleted_counts: dict[str, int] = {}

    with sqlite3.connect(str(db_path)) as conn:
        cursor = conn.cursor()
        existing_tables = {
            row[0]
            for row in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }

        total_deleted = 0
        for table in TABLES:
            if table not in existing_tables:
                deleted_counts[table] = 0
                continue

            cursor.execute(
                f"DELETE FROM {table} WHERE date(date) < date(?)",
                (cutoff_date,),
            )
            deleted = cursor.rowcount if cursor.rowcount and cursor.rowcount > 0 else 0
            deleted_counts[table] = deleted
            total_deleted += deleted

        conn.commit()

        if total_deleted > 0:
            cursor.execute("VACUUM")

    print(f"Trimmed {db_path.name} (removed rows before {cutoff_date}, keeping latest {days} days):")
    for table, count in deleted_counts.items():
        print(f"  {table}: deleted {count} rows")

    return deleted_counts


def main() -> None:
    trim_recent_db()


if __name__ == "__main__":
    main()

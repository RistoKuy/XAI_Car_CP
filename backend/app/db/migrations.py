from sqlalchemy import text

from app.db.session import engine


def ensure_etl_columns() -> None:
    if engine.dialect.name == "sqlite":
        return
    statements = [
        "ALTER TABLE datasets ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'READY'",
        "ALTER TABLE datasets ADD COLUMN IF NOT EXISTS row_count BIGINT DEFAULT 0",
        "ALTER TABLE datasets ADD COLUMN IF NOT EXISTS valid_rows BIGINT DEFAULT 0",
        "ALTER TABLE datasets ADD COLUMN IF NOT EXISTS rejected_rows BIGINT DEFAULT 0",
        "ALTER TABLE etl_jobs ADD COLUMN IF NOT EXISTS dataset_revision INTEGER",
        "ALTER TABLE etl_jobs ADD COLUMN IF NOT EXISTS snapshot_path VARCHAR(1024)",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

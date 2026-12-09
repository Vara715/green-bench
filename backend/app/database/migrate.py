import fcntl
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from app.database.connection import engine
from app.core.config import DATA_DIR


def migrate():
    with (DATA_DIR / "migration.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = engine.url.database
        if (
            path
            and Path(path).is_file()
            and "alembic_version" not in inspect(engine).get_table_names()
        ):
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
            with (
                sqlite3.connect(path) as source,
                sqlite3.connect(f"{path}.{stamp}.bak") as backup,
            ):
                source.backup(backup)
        cfg = Config()
        cfg.set_main_option(
            "script_location", str(Path(__file__).resolve().parents[2] / "migrations")
        )
        command.upgrade(cfg, "head")

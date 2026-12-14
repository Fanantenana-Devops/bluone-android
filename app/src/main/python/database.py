import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Sur Android, BLUONE_DATA_DIR pointe vers getFilesDir() (inscriptible).
# Sur desktop, on retombe sur le dossier du module.
DB_DIR = Path(os.environ.get("BLUONE_DATA_DIR", Path(__file__).parent))
DB_PATH = DB_DIR / "bluone.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def init_db() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
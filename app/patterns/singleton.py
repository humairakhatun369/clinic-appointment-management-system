from contextlib import contextmanager
import sqlite3
import threading
from pathlib import Path
from app.config import AppConfig


class DatabaseConnectionManager:
    """Thread-safe Singleton managing SQLite database path and connections."""

    _instance = None
    _lock = threading.Lock()

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or AppConfig.DEFAULT_DB_PATH
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_instance(cls, db_path: str | None = None) -> "DatabaseConnectionManager":
        """Return the single DatabaseConnectionManager instance."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls(db_path=db_path)
            elif db_path is not None and cls._instance.db_path != db_path:
                cls._instance.db_path = db_path
                if db_path != ":memory:":
                    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton instance (used for isolated unit tests)."""
        with cls._lock:
            cls._instance = None

    @contextmanager
    def get_connection(self):
        """Open a configured SQLite connection and close it cleanly on exit."""
        conn = sqlite3.connect(self.db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
        finally:
            conn.close()

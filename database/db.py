import sqlite3
import threading
from config import DB_PATH
from typing import List, Dict, Any, Optional

class DBManager:
    """
    Thread-safe database manager.
    Note: SQLite objects cannot be shared between threads.
    Each method opens a new connection to ensure safety across UI and Bot processes.
    """
    
    @staticmethod
    def get_connection():
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row # Access columns by name
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @staticmethod
    def execute_query(query: str, params: tuple = ()) -> bool:
        """Execute a write operation (INSERT, UPDATE, DELETE)"""
        try:
            conn = DBManager.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"DB Error: {e}")
            return False

    @staticmethod
    def fetch_all(query: str, params: tuple = ()) -> List[dict]:
        """Fetch multiple rows"""
        try:
            conn = DBManager.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return rows
        except Exception as e:
            print(f"DB Fetch Error: {e}")
            return []

    @staticmethod
    def fetch_one(query: str, params: tuple = ()) -> Optional[dict]:
        """Fetch single row"""
        try:
            conn = DBManager.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"DB Fetch One Error: {e}")
            return None

    # --- Specific Helpers for Teachers ---
    
    @staticmethod
    def get_teacher_by_pin(pin_hash: str):
        return DBManager.fetch_one("SELECT * FROM teachers WHERE pin_hash = ?", (pin_hash,))

    @staticmethod
    def get_teacher_by_chat_id(chat_id: int):
        return DBManager.fetch_one("SELECT * FROM teachers WHERE telegram_chat_id = ?", (chat_id,))
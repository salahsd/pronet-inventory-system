# -*- coding: utf-8 -*-
"""
PRONET - Database Manager
إدارة الاتصال بقاعدة البيانات وتنفيذ العمليات
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

import bcrypt

from config import (
    DATABASE_PATH, DEFAULT_ADMIN_USERNAME,
    DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_FULLNAME,
    APP_VERSION
)
from database.models import ALL_TABLES, CREATE_INDEXES


class DatabaseManager:
    """
    Manages SQLite database connections, table creation,
    and provides helper methods for CRUD operations.
    
    Uses context manager pattern for safe connections.
    """

    _instance = None

    def __new__(cls):
        """Singleton pattern - one database manager for the entire app."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._db_path = DATABASE_PATH
        self._initialize_database()

    def _initialize_database(self):
        """Create the database and all tables if they don't exist."""
        # Ensure the database directory exists
        os.makedirs(os.path.dirname(self._db_path), exist_ok=True)

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Enable WAL mode for better concurrent read performance
            cursor.execute("PRAGMA journal_mode=WAL;")
            # Enable foreign key support
            cursor.execute("PRAGMA foreign_keys=ON;")

            # Create all tables
            for table_sql in ALL_TABLES:
                cursor.execute(table_sql)
                
            # Migrations (Add columns if they don't exist)
            try:
                cursor.execute("ALTER TABLE users ADD COLUMN email TEXT DEFAULT ''")
            except Exception:
                pass # Column already exists

            # Create indexes
            for index_sql in CREATE_INDEXES:
                cursor.execute(index_sql)

            conn.commit()

        # Seed default data
        self._seed_default_data()

        print(f"[INFO] Database initialized at: {self._db_path}")

    def _seed_default_data(self):
        """Insert default admin user and initial settings if they don't exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Check if admin user exists
            cursor.execute(
                "SELECT COUNT(*) FROM users WHERE username = ?",
                (DEFAULT_ADMIN_USERNAME,)
            )
            if cursor.fetchone()[0] == 0:
                # Hash the default password
                password_hash = bcrypt.hashpw(
                    DEFAULT_ADMIN_PASSWORD.encode('utf-8'),
                    bcrypt.gensalt()
                ).decode('utf-8')

                cursor.execute(
                    """INSERT INTO users (username, password_hash, full_name, role, is_active)
                       VALUES (?, ?, ?, 'admin', 1)""",
                    (DEFAULT_ADMIN_USERNAME, password_hash, DEFAULT_ADMIN_FULLNAME)
                )
                print(f"[INFO] Default admin user created: {DEFAULT_ADMIN_USERNAME}")

            # Insert default settings
            default_settings = {
                "app_version": APP_VERSION,
                "language": "ar",
                "theme": "dark",
                "company_name": "PRONET Store",
                "company_address": "",
                "company_phone": "",
                "company_tax_id": "",
                "currency": "DZD",
                "auto_backup": "1",
                "thermal_printer": "1",
                "a4_printer": "1",
                "last_backup": "",
                "invoice_counter": "0",
                "purchase_counter": "0",
            }

            for key, value in default_settings.items():
                cursor.execute(
                    """INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)""",
                    (key, value)
                )

            conn.commit()

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        Ensures proper connection handling and cleanup.
        
        Usage:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM products")
        """
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        conn.execute("PRAGMA foreign_keys=ON;")
        try:
            yield conn
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    # ──────────────────────────────────────────
    # Generic CRUD Operations
    # ──────────────────────────────────────────

    def execute_query(self, query: str, params: tuple = ()) -> list:
        """
        Execute a SELECT query and return all results as list of dicts.
        
        Args:
            query: SQL SELECT statement
            params: Query parameters
            
        Returns:
            List of dictionaries representing rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def execute_one(self, query: str, params: tuple = ()) -> dict | None:
        """
        Execute a SELECT query and return the first result.
        
        Returns:
            Dictionary representing the row, or None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None

    def execute_insert(self, query: str, params: tuple = ()) -> int:
        """
        Execute an INSERT query and return the last inserted row ID.
        
        Returns:
            The ID of the newly inserted row
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Execute an UPDATE or DELETE query and return affected row count.
        
        Returns:
            Number of rows affected
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount

    def execute_many(self, query: str, params_list: list) -> int:
        """
        Execute a query with multiple parameter sets (batch operation).
        
        Returns:
            Number of rows affected
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount

    def execute_transaction(self, queries: list[tuple]) -> bool:
        """
        Execute multiple queries as a single transaction.
        All succeed or all fail.
        
        Args:
            queries: List of (query_string, params_tuple) pairs
            
        Returns:
            True if all queries executed successfully
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                for query, params in queries:
                    cursor.execute(query, params)
                conn.commit()
                return True
            except Exception as e:
                conn.rollback()
                print(f"[ERROR] Transaction failed: {e}")
                return False

    # ──────────────────────────────────────────
    # Settings Management
    # ──────────────────────────────────────────

    def get_setting(self, key: str, default: str = "") -> str:
        """Get a setting value by key."""
        result = self.execute_one(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        return result["value"] if result else default

    def set_setting(self, key: str, value: str):
        """Set a setting value (insert or update)."""
        self.execute_update(
            """INSERT INTO settings (key, value, updated_at) 
               VALUES (?, ?, datetime('now', 'localtime'))
               ON CONFLICT(key) DO UPDATE SET 
               value = excluded.value, 
               updated_at = excluded.updated_at""",
            (key, value)
        )

    # ──────────────────────────────────────────
    # Invoice Number Generation
    # ──────────────────────────────────────────

    def generate_invoice_number(self, prefix: str = "INV") -> str:
        """
        Generate a unique invoice number.
        Format: PREFIX-YYYYMMDD-XXXX (e.g., INV-20260510-0001)
        """
        counter_key = "invoice_counter" if prefix == "INV" else "purchase_counter"
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get and increment counter
            cursor.execute("SELECT value FROM settings WHERE key = ?", (counter_key,))
            row = cursor.fetchone()
            counter = int(row["value"]) + 1 if row else 1
            
            # Update counter
            cursor.execute(
                """INSERT INTO settings (key, value, updated_at) 
                   VALUES (?, ?, datetime('now', 'localtime'))
                   ON CONFLICT(key) DO UPDATE SET 
                   value = excluded.value, updated_at = excluded.updated_at""",
                (counter_key, str(counter))
            )
            conn.commit()
        
        date_str = datetime.now().strftime("%Y%m%d")
        return f"{prefix}-{date_str}-{counter:04d}"

    # ──────────────────────────────────────────
    # Utility Methods
    # ──────────────────────────────────────────

    def table_exists(self, table_name: str) -> bool:
        """Check if a table exists in the database."""
        result = self.execute_one(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        return result is not None

    def get_table_count(self, table_name: str) -> int:
        """Get the number of rows in a table."""
        result = self.execute_one(f"SELECT COUNT(*) as count FROM {table_name}")
        return result["count"] if result else 0

    def get_db_path(self) -> str:
        """Get the database file path."""
        return self._db_path

    def get_db_size(self) -> str:
        """Get the database file size in human-readable format."""
        if os.path.exists(self._db_path):
            size = os.path.getsize(self._db_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024:
                    return f"{size:.1f} {unit}"
                size /= 1024
        return "0 B"


# Global instance
db = DatabaseManager()

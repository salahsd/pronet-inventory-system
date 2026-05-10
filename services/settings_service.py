# -*- coding: utf-8 -*-
"""
PRONET - Settings Service
خدمة إدارة إعدادات التطبيق
"""

from database.db_manager import db


class SettingsService:
    """Business logic for application settings."""

    @staticmethod
    def get_all() -> dict:
        """Get all settings as a dictionary {key: value}."""
        rows = db.execute_query("SELECT key, value FROM settings")
        return {r['key']: r['value'] for r in rows}

    @staticmethod
    def get(key: str, default: str = "") -> str:
        """Get a specific setting value by key."""
        result = db.execute_one("SELECT value FROM settings WHERE key = ?", (key,))
        return result['value'] if result else default

    @staticmethod
    def set(key: str, value: str) -> bool:
        """Set or update a setting value."""
        # Using INSERT OR REPLACE (SQLite specific)
        query = """
            INSERT INTO settings (key, value, updated_at) 
            VALUES (?, ?, datetime('now', 'localtime'))
            ON CONFLICT(key) DO UPDATE SET 
                value = excluded.value, 
                updated_at = excluded.updated_at
        """
        affected = db.execute_update(query, (key, str(value)))
        return affected > 0

    @staticmethod
    def set_multiple(settings_dict: dict) -> bool:
        """Set multiple settings at once."""
        try:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                for key, value in settings_dict.items():
                    cursor.execute(
                        """INSERT INTO settings (key, value, updated_at) 
                           VALUES (?, ?, datetime('now', 'localtime'))
                           ON CONFLICT(key) DO UPDATE SET 
                               value = excluded.value, 
                               updated_at = excluded.updated_at""",
                        (key, str(value))
                    )
                conn.commit()
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save multiple settings: {e}")
            return False

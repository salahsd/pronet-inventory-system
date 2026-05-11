# -*- coding: utf-8 -*-
"""
PRONET - Backup Manager
نظام النسخ الاحتياطي لقاعدة البيانات
"""

import shutil
import os
from datetime import datetime
from config import DATABASE_PATH


class BackupManager:
    """Handles database backup and restore operations."""

    BACKUP_DIR = os.path.join(os.path.dirname(DATABASE_PATH), "backups")

    @staticmethod
    def create_backup(custom_path: str = None) -> str | None:
        """
        Create a backup copy of the database.
        
        Args:
            custom_path: Optional custom destination path. If None, saves to default backup dir.
            
        Returns:
            The path of the created backup file, or None on failure.
        """
        try:
            if not os.path.exists(DATABASE_PATH):
                print("[BackupManager] Database file not found!")
                return None

            if custom_path:
                dest = custom_path
            else:
                os.makedirs(BackupManager.BACKUP_DIR, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"pronet_backup_{timestamp}.db"
                dest = os.path.join(BackupManager.BACKUP_DIR, filename)

            shutil.copy2(DATABASE_PATH, dest)
            print(f"[BackupManager] Backup created successfully: {dest}")
            return dest

        except Exception as e:
            print(f"[ERROR] Backup failed: {e}")
            return None

    @staticmethod
    def restore_backup(backup_path: str) -> bool:
        """
        Restore the database from a backup file.
        
        Args:
            backup_path: Path to the backup .db file.
            
        Returns:
            True if restore was successful.
        """
        try:
            if not os.path.exists(backup_path):
                print("[BackupManager] Backup file not found!")
                return False

            # Safety: create a backup of current DB before restoring
            safety_dir = os.path.join(BackupManager.BACKUP_DIR, "pre_restore")
            os.makedirs(safety_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safety_path = os.path.join(safety_dir, f"pre_restore_{timestamp}.db")
            shutil.copy2(DATABASE_PATH, safety_path)
            print(f"[BackupManager] Safety backup saved: {safety_path}")

            # Overwrite with chosen backup
            shutil.copy2(backup_path, DATABASE_PATH)
            print(f"[BackupManager] Database restored from: {backup_path}")
            return True

        except Exception as e:
            print(f"[ERROR] Restore failed: {e}")
            return False

    @staticmethod
    def list_backups() -> list[dict]:
        """
        List all available backups in the default directory.
        
        Returns:
            List of dicts with 'filename', 'path', 'size_mb', 'date'.
        """
        backups = []
        if not os.path.exists(BackupManager.BACKUP_DIR):
            return backups

        for f in sorted(os.listdir(BackupManager.BACKUP_DIR), reverse=True):
            if f.endswith(".db"):
                fpath = os.path.join(BackupManager.BACKUP_DIR, f)
                size_mb = round(os.path.getsize(fpath) / (1024 * 1024), 2)
                mod_time = datetime.fromtimestamp(os.path.getmtime(fpath)).strftime("%Y-%m-%d %H:%M")
                backups.append({
                    'filename': f,
                    'path': fpath,
                    'size_mb': size_mb,
                    'date': mod_time
                })
        return backups

    @staticmethod
    def delete_old_backups(keep_count: int = 10):
        """Keep only the latest N backups and delete older ones."""
        try:
            backups = BackupManager.list_backups()
            if len(backups) > keep_count:
                for old in backups[keep_count:]:
                    os.remove(old['path'])
                    print(f"[BackupManager] Deleted old backup: {old['filename']}")
        except Exception as e:
            print(f"[ERROR] Cleanup failed: {e}")

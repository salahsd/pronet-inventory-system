# -*- coding: utf-8 -*-
"""
PRONET - Authentication Service
خدمة المصادقة وإدارة الصلاحيات
"""

import bcrypt
from database.db_manager import db
from config import ROLES
from datetime import datetime
import threading


class AuthService:
    """
    Handles user authentication, registration, and permission checks.
    """

    _current_user = None

    @staticmethod
    def login(username: str, password: str) -> dict | None:
        """
        Authenticate a user with username and password.
        
        Returns:
            User dict if successful, None if failed
        """
        user = db.execute_one(
            "SELECT * FROM users WHERE username = ? AND is_active = 1",
            (username,)
        )
        
        if user and bcrypt.checkpw(
            password.encode('utf-8'),
            user['password_hash'].encode('utf-8')
        ):
            AuthService._current_user = {
                'id': user['id'],
                'username': user['username'],
                'full_name': user['full_name'],
                'email': user.get('email', ''),
                'role': user['role'],
                'session_start': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            return AuthService._current_user
        
        return None

    @staticmethod
    def logout():
        """Clear current user session and send report."""
        if AuthService._current_user:
            # Trigger session report in background
            try:
                from services.email_service import EmailService
                user_copy = AuthService._current_user.copy()
                threading.Thread(target=EmailService.send_session_report, args=(user_copy,), daemon=True).start()
            except ImportError:
                pass
        AuthService._current_user = None

    @staticmethod
    def get_current_user() -> dict | None:
        """Get the currently logged-in user."""
        return AuthService._current_user

    @staticmethod
    def is_logged_in() -> bool:
        """Check if a user is currently logged in."""
        return AuthService._current_user is not None

    @staticmethod
    def has_permission(permission: str) -> bool:
        """
        Check if the current user has a specific permission.
        
        Args:
            permission: Permission string (e.g., 'pos', 'inventory', 'products')
        """
        if not AuthService._current_user:
            return False
        
        role = AuthService._current_user['role']
        role_config = ROLES.get(role, {})
        permissions = role_config.get('permissions', [])
        
        return 'all' in permissions or permission in permissions

    @staticmethod
    def get_role_name(role: str, lang: str = "ar") -> str:
        """Get localized role display name."""
        role_config = ROLES.get(role, {})
        key = f"name_{lang}"
        return role_config.get(key, role)

    @staticmethod
    def create_user(username: str, password: str, full_name: str, role: str, email: str = "") -> int | None:
        """
        Create a new user.
        
        Returns:
            New user ID if successful, None if failed
        """
        try:
            password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            
            user_id = db.execute_insert(
                """INSERT INTO users (username, password_hash, full_name, email, role, is_active)
                   VALUES (?, ?, ?, ?, ?, 1)""",
                (username, password_hash, full_name, email, role)
            )
            return user_id
        except Exception as e:
            print(f"[ERROR] Failed to create user: {e}")
            return None

    @staticmethod
    def update_user(user_id: int, full_name: str = None, role: str = None,
                    is_active: bool = None, password: str = None, email: str = None) -> bool:
        """Update user details."""
        updates = []
        params = []
        
        if full_name is not None:
            updates.append("full_name = ?")
            params.append(full_name)
        if email is not None:
            updates.append("email = ?")
            params.append(email)
        if role is not None:
            updates.append("role = ?")
            params.append(role)
        if is_active is not None:
            updates.append("is_active = ?")
            params.append(1 if is_active else 0)
        if password is not None:
            password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            updates.append("password_hash = ?")
            params.append(password_hash)
        
        if not updates:
            return False
        
        updates.append("updated_at = datetime('now', 'localtime')")
        params.append(user_id)
        
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        affected = db.execute_update(query, tuple(params))
        return affected > 0

    @staticmethod
    def get_all_users() -> list:
        """Get all users (excluding password hash)."""
        return db.execute_query(
            """SELECT id, username, full_name, email, role, is_active, created_at 
               FROM users ORDER BY id"""
        )

    @staticmethod
    def delete_user(user_id: int) -> bool:
        """Delete a user (cannot delete own account or last admin)."""
        if AuthService._current_user and AuthService._current_user['id'] == user_id:
            return False
        
        # Check if this is the last admin
        user = db.execute_one("SELECT role FROM users WHERE id = ?", (user_id,))
        if user and user['role'] == 'admin':
            admin_count = db.execute_one(
                "SELECT COUNT(*) as count FROM users WHERE role = 'admin' AND is_active = 1"
            )
            if admin_count and admin_count['count'] <= 1:
                return False
        
        affected = db.execute_update("DELETE FROM users WHERE id = ?", (user_id,))
        return affected > 0

    @staticmethod
    def change_password(user_id: int, old_password: str, new_password: str) -> bool:
        """Change a user's password after verifying the old one."""
        user = db.execute_one("SELECT password_hash FROM users WHERE id = ?", (user_id,))
        if not user:
            return False
        
        if not bcrypt.checkpw(old_password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            return False
        
        new_hash = bcrypt.hashpw(
            new_password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        affected = db.execute_update(
            "UPDATE users SET password_hash = ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
            (new_hash, user_id)
        )
        return affected > 0

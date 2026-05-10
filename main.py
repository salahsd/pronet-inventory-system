# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║                        PRONET v1.0                          ║
║            نظام تسيير المحلات والمخازن                       ║
║      Shop & Warehouse Management System                     ║
║                                                              ║
║  Système de Gestion des Magasins et Entrepôts               ║
╚══════════════════════════════════════════════════════════════╝

Entry point for the PRONET application.
Initializes the database, shows login window, 
then launches the main application.
"""

import sys
import os

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk

from config import APP_NAME, THEME_MODE, COLOR_THEME
from database.db_manager import db  # This initializes the database


def main():
    """Application entry point."""
    # Set theme
    ctk.set_appearance_mode(THEME_MODE)
    ctk.set_default_color_theme(COLOR_THEME)

    # Load saved language preference
    saved_lang = db.get_setting("language", "ar")
    from locales.i18n import i18n
    i18n.set_language(saved_lang)

    # Create hidden root window
    root = ctk.CTk()
    root.withdraw()  # Hide until login is complete

    def on_login_success(user):
        """Called when login is successful."""
        root.destroy()
        
        # Launch main application
        from gui.app import MainApp
        app = MainApp(user)
        app.mainloop()

    # Show login window
    from gui.login_window import LoginWindow
    login_window = LoginWindow(root, on_login_success=on_login_success)

    # Start the event loop
    root.mainloop()


if __name__ == "__main__":
    main()

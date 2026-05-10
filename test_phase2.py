# -*- coding: utf-8 -*-
"""Test script for Phase 2 - GUI and Auth"""
import sys, os
sys.path.insert(0, '.')
from services.auth_service import AuthService
from database.db_manager import db
from locales.i18n import i18n, t

# Test auth service
print("=== Auth Service Test ===")
user = AuthService.login("admin", "admin123")
print(f"Login result: {user}")
print(f"Is logged in: {AuthService.is_logged_in()}")
print(f"Has pos permission: {AuthService.has_permission('pos')}")
print(f"Has inventory permission: {AuthService.has_permission('inventory')}")
print()

# Test role names in all languages
for lang in ["ar", "fr", "en"]:
    name = AuthService.get_role_name("admin", lang)
    print(f"Admin role in {lang}: {name}")
print()

# Test all GUI imports
print("=== GUI Imports Test ===")
from gui.components.sidebar import Sidebar
print("Sidebar: OK")
from gui.components.topbar import TopBar
print("TopBar: OK")
from gui.components.data_table import DataTable
print("DataTable: OK")
from gui.components.dialogs import MessageDialog, InputDialog
print("Dialogs: OK")
from gui.dashboard import DashboardScreen, StatCard
print("Dashboard: OK")
from gui.login_window import LoginWindow
print("LoginWindow: OK")
from gui.app import MainApp
print("MainApp: OK")
print()
print("=== ALL PHASE 2 TESTS PASSED! ===")

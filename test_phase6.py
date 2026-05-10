# -*- coding: utf-8 -*-
"""Test script for Phase 6 - Reports and Settings"""
import sys
sys.path.insert(0, '.')

from services.settings_service import SettingsService
from services.report_service import ReportService
from utils.export import export_to_excel, export_to_pdf
import os

print("=== Phase 6 Tests ===")

# Settings
SettingsService.set("test_key", "test_value")
val = SettingsService.get("test_key")
print(f"Setting test_key: {val}")

# Reports
inventory = ReportService.get_inventory_report()
print(f"Inventory items count: {len(inventory)}")

# Export dummy data
dummy_data = [{"ID": 1, "Name": "Product A", "Price": 1500}, {"ID": 2, "Name": "Product B", "Price": 2000}]
excel_file = export_to_excel(dummy_data, "test_excel")
print(f"Exported Excel: {excel_file}")

headers = ["ID", "Name", "Price"]
rows = [[1, "Product A", 1500], [2, "Product B", 2000]]
pdf_file = export_to_pdf("Test PDF Report", headers, rows, "test_pdf")
print(f"Exported PDF: {pdf_file}")

print("\n=== GUI Imports Test ===")
from gui.reports_screen import ReportsScreen
print("ReportsScreen: OK")
from gui.settings_screen import SettingsScreen
print("SettingsScreen: OK")

print("\n=== ALL PHASE 6 TESTS PASSED! ===")

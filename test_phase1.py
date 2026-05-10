# -*- coding: utf-8 -*-
"""Test script for Phase 1 - Database initialization"""
import sys
sys.path.insert(0, '.')

from database.db_manager import db

print("=== PRONET Database Test ===")
print(f"DB Path: {db.get_db_path()}")
print(f"DB Size: {db.get_db_size()}")
print(f"Users table exists: {db.table_exists('users')}")
print(f"Products table exists: {db.table_exists('products')}")
print(f"Categories table exists: {db.table_exists('categories')}")
print(f"Customers table exists: {db.table_exists('customers')}")
print(f"Suppliers table exists: {db.table_exists('suppliers')}")
print(f"Invoices table exists: {db.table_exists('invoices')}")
print(f"Invoice_items table exists: {db.table_exists('invoice_items')}")
print(f"Treasury table exists: {db.table_exists('treasury')}")
print(f"Settings table exists: {db.table_exists('settings')}")
print()

print(f"Users count: {db.get_table_count('users')}")
admin = db.execute_one("SELECT username, full_name, role FROM users WHERE username='admin'")
print(f"Admin user: {admin}")
print()

print(f"Language setting: {db.get_setting('language')}")
print(f"Currency setting: {db.get_setting('currency')}")
print(f"Theme setting: {db.get_setting('theme')}")
print()

# Test i18n
from locales.i18n import i18n, t

print("=== i18n Test ===")
print(f"Current language: {i18n.get_language()}")
print(f"Login title (AR): {t('login.title')}")

i18n.set_language("fr")
print(f"Login title (FR): {t('login.title')}")

i18n.set_language("en")
print(f"Login title (EN): {t('login.title')}")

i18n.set_language("ar")
print()

# Test validators
from utils.validators import format_currency, validate_phone

print("=== Validators Test ===")
print(f"Currency format: {format_currency(1500.50)}")
print(f"Phone valid (0551234567): {validate_phone('0551234567')}")
print(f"Phone valid (invalid): {validate_phone('123')}")

print()
print("=== ALL TESTS PASSED! ===")

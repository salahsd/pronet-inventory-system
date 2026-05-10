# -*- coding: utf-8 -*-
"""
PRONET - Configuration Module
إعدادات البرنامج العامة
"""

import os
import json

# ──────────────────────────────────────────────
# Application Info
# ──────────────────────────────────────────────
APP_NAME = "PRONET"
APP_NAME_AR = "برونت"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "نظام تسيير المحلات والمخازن"

# ──────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "pronet.db")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
ICONS_DIR = os.path.join(ASSETS_DIR, "icons")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
LOCALES_DIR = os.path.join(BASE_DIR, "locales")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
IMAGES_DIR = os.path.join(ASSETS_DIR, "product_images")

# ──────────────────────────────────────────────
# Currency
# ──────────────────────────────────────────────
CURRENCY_CODE = "DZD"
CURRENCY_NAME_AR = "دينار جزائري"
CURRENCY_NAME_FR = "Dinar Algérien"
CURRENCY_NAME_EN = "Algerian Dinar"
CURRENCY_SYMBOL = "د.ج"
CURRENCY_DECIMAL_PLACES = 2

# ──────────────────────────────────────────────
# Language Settings
# ──────────────────────────────────────────────
SUPPORTED_LANGUAGES = {
    "ar": {"name": "العربية", "direction": "rtl", "flag": "🇩🇿"},
    "fr": {"name": "Français", "direction": "ltr", "flag": "🇫🇷"},
    "en": {"name": "English", "direction": "ltr", "flag": "🇬🇧"},
}
DEFAULT_LANGUAGE = "ar"

# ──────────────────────────────────────────────
# UI Theme Settings
# ──────────────────────────────────────────────
THEME_MODE = "dark"  # "dark", "light", "system"
COLOR_THEME = "blue"  # CustomTkinter color theme

# Custom Colors
COLORS = {
    "primary": "#1E88E5",
    "primary_dark": "#1565C0",
    "primary_light": "#42A5F5",
    "secondary": "#26A69A",
    "accent": "#FF7043",
    "success": "#66BB6A",
    "warning": "#FFA726",
    "danger": "#EF5350",
    "info": "#29B6F6",
    "bg_dark": "#1A1A2E",
    "bg_card": "#16213E",
    "bg_sidebar": "#0F3460",
    "text_primary": "#FFFFFF",
    "text_secondary": "#B0BEC5",
    "border": "#2A2A4A",
    "gradient_start": "#667eea",
    "gradient_end": "#764ba2",
}

# ──────────────────────────────────────────────
# Window Settings
# ──────────────────────────────────────────────
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 700
LOGIN_WINDOW_WIDTH = 500
LOGIN_WINDOW_HEIGHT = 600

# ──────────────────────────────────────────────
# Inventory Settings
# ──────────────────────────────────────────────
DEFAULT_MIN_QUANTITY = 5  # تنبيه عند وصول الكمية لهذا الحد
BARCODE_PREFIX = "PRO"    # بادئة الباركود التلقائي

# ──────────────────────────────────────────────
# Invoice Settings
# ──────────────────────────────────────────────
INVOICE_PREFIX = "INV"
PURCHASE_PREFIX = "PUR"
INVOICE_COMPANY_NAME = "PRONET Store"
INVOICE_COMPANY_ADDRESS = ""
INVOICE_COMPANY_PHONE = ""
INVOICE_COMPANY_TAX_ID = ""

# ──────────────────────────────────────────────
# Printing Settings
# ──────────────────────────────────────────────
THERMAL_PRINTER_WIDTH = 80  # mm
A4_PRINTER_ENABLED = True
THERMAL_PRINTER_ENABLED = True

# ──────────────────────────────────────────────
# Backup Settings
# ──────────────────────────────────────────────
AUTO_BACKUP_ENABLED = True
BACKUP_INTERVAL_HOURS = 24
MAX_BACKUPS = 30  # عدد النسخ الاحتياطية المحفوظة

# ──────────────────────────────────────────────
# Default Admin Credentials
# ──────────────────────────────────────────────
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_ADMIN_FULLNAME = "المدير العام"

# ──────────────────────────────────────────────
# User Roles
# ──────────────────────────────────────────────
ROLES = {
    "admin": {
        "name_ar": "مدير",
        "name_fr": "Administrateur",
        "name_en": "Administrator",
        "permissions": ["all"]
    },
    "cashier": {
        "name_ar": "كاشير",
        "name_fr": "Caissier",
        "name_en": "Cashier",
        "permissions": ["pos", "view_products", "view_customers", "invoices"]
    },
    "storekeeper": {
        "name_ar": "أمين مخزن",
        "name_fr": "Magasinier",
        "name_en": "Storekeeper",
        "permissions": ["inventory", "products", "categories", "purchases", "suppliers", "invoices"]
    }
}

# ──────────────────────────────────────────────
# Ensure required directories exist
# ──────────────────────────────────────────────
def ensure_directories():
    """Create all required directories if they don't exist."""
    dirs = [
        DATABASE_DIR, ASSETS_DIR, ICONS_DIR, FONTS_DIR,
        LOCALES_DIR, BACKUP_DIR, EXPORTS_DIR, IMAGES_DIR
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)


# Auto-create directories on import
ensure_directories()

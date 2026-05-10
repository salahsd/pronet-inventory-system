# -*- coding: utf-8 -*-
"""
PRONET - Database Models
تعريف جداول قاعدة البيانات
"""

# ──────────────────────────────────────────────
# SQL statements for creating all database tables
# ──────────────────────────────────────────────

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT    NOT NULL UNIQUE,
    password_hash   TEXT    NOT NULL,
    full_name       TEXT    NOT NULL,
    email           TEXT    DEFAULT '',
    role            TEXT    NOT NULL DEFAULT 'cashier'
                            CHECK (role IN ('admin', 'cashier', 'storekeeper')),
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""

CREATE_CATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS categories (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL UNIQUE,
    description     TEXT    DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""

CREATE_PRODUCTS_TABLE = """
CREATE TABLE IF NOT EXISTS products (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    barcode         TEXT    UNIQUE,
    category_id     INTEGER,
    purchase_price  REAL    NOT NULL DEFAULT 0.0,
    selling_price   REAL    NOT NULL DEFAULT 0.0,
    quantity        INTEGER NOT NULL DEFAULT 0,
    min_quantity    INTEGER NOT NULL DEFAULT 5,
    image_path      TEXT    DEFAULT '',
    description     TEXT    DEFAULT '',
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);
"""

CREATE_CUSTOMERS_TABLE = """
CREATE TABLE IF NOT EXISTS customers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    phone           TEXT    DEFAULT '',
    address         TEXT    DEFAULT '',
    balance         REAL    NOT NULL DEFAULT 0.0,
    notes           TEXT    DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""

CREATE_SUPPLIERS_TABLE = """
CREATE TABLE IF NOT EXISTS suppliers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    phone           TEXT    DEFAULT '',
    address         TEXT    DEFAULT '',
    balance         REAL    NOT NULL DEFAULT 0.0,
    notes           TEXT    DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""

CREATE_INVOICES_TABLE = """
CREATE TABLE IF NOT EXISTS invoices (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number  TEXT    NOT NULL UNIQUE,
    invoice_type    TEXT    NOT NULL DEFAULT 'sale'
                            CHECK (invoice_type IN ('sale', 'purchase', 'return')),
    customer_id     INTEGER,
    supplier_id     INTEGER,
    user_id         INTEGER NOT NULL,
    total_amount    REAL    NOT NULL DEFAULT 0.0,
    discount        REAL    NOT NULL DEFAULT 0.0,
    tax_amount      REAL    NOT NULL DEFAULT 0.0,
    net_amount      REAL    NOT NULL DEFAULT 0.0,
    paid_amount     REAL    NOT NULL DEFAULT 0.0,
    remaining_amount REAL   NOT NULL DEFAULT 0.0,
    payment_method  TEXT    NOT NULL DEFAULT 'cash'
                            CHECK (payment_method IN ('cash', 'credit', 'mixed')),
    notes           TEXT    DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id)     REFERENCES users(id)
);
"""

CREATE_INVOICE_ITEMS_TABLE = """
CREATE TABLE IF NOT EXISTS invoice_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id      INTEGER NOT NULL,
    product_id      INTEGER NOT NULL,
    product_name    TEXT    NOT NULL,
    quantity        INTEGER NOT NULL DEFAULT 1,
    unit_price      REAL    NOT NULL DEFAULT 0.0,
    cost_price      REAL    NOT NULL DEFAULT 0.0,
    discount        REAL    NOT NULL DEFAULT 0.0,
    total_price     REAL    NOT NULL DEFAULT 0.0,
    FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
"""

CREATE_TREASURY_TABLE = """
CREATE TABLE IF NOT EXISTS treasury (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_type    TEXT    NOT NULL 
                                CHECK (transaction_type IN ('income', 'expense')),
    amount              REAL    NOT NULL DEFAULT 0.0,
    description         TEXT    DEFAULT '',
    category            TEXT    DEFAULT 'general',
    reference_type      TEXT    DEFAULT '',
    reference_id        INTEGER DEFAULT NULL,
    user_id             INTEGER NOT NULL,
    created_at          TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""

CREATE_SETTINGS_TABLE = """
CREATE TABLE IF NOT EXISTS settings (
    key             TEXT    PRIMARY KEY,
    value           TEXT    NOT NULL,
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""

# ──────────────────────────────────────────────
# Indexes for better query performance
# ──────────────────────────────────────────────

CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode);",
    "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);",
    "CREATE INDEX IF NOT EXISTS idx_invoices_number ON invoices(invoice_number);",
    "CREATE INDEX IF NOT EXISTS idx_invoices_type ON invoices(invoice_type);",
    "CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(created_at);",
    "CREATE INDEX IF NOT EXISTS idx_invoices_customer ON invoices(customer_id);",
    "CREATE INDEX IF NOT EXISTS idx_invoices_supplier ON invoices(supplier_id);",
    "CREATE INDEX IF NOT EXISTS idx_invoice_items_invoice ON invoice_items(invoice_id);",
    "CREATE INDEX IF NOT EXISTS idx_treasury_type ON treasury(transaction_type);",
    "CREATE INDEX IF NOT EXISTS idx_treasury_date ON treasury(created_at);",
    "CREATE INDEX IF NOT EXISTS idx_customers_name ON customers(name);",
    "CREATE INDEX IF NOT EXISTS idx_suppliers_name ON suppliers(name);",
]

# ──────────────────────────────────────────────
# All tables in creation order (respecting foreign keys)
# ──────────────────────────────────────────────

ALL_TABLES = [
    CREATE_USERS_TABLE,
    CREATE_CATEGORIES_TABLE,
    CREATE_PRODUCTS_TABLE,
    CREATE_CUSTOMERS_TABLE,
    CREATE_SUPPLIERS_TABLE,
    CREATE_INVOICES_TABLE,
    CREATE_INVOICE_ITEMS_TABLE,
    CREATE_TREASURY_TABLE,
    CREATE_SETTINGS_TABLE,
]

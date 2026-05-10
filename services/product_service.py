# -*- coding: utf-8 -*-
"""
PRONET - Product & Category Service
خدمة إدارة المنتجات والتصنيفات
"""

import os
import random
import string
from datetime import datetime

from database.db_manager import db
from config import BARCODE_PREFIX, DEFAULT_MIN_QUANTITY, IMAGES_DIR


class CategoryService:
    """Business logic for category management."""

    @staticmethod
    def get_all() -> list:
        """Get all categories with product count."""
        return db.execute_query(
            """SELECT c.*, 
                      (SELECT COUNT(*) FROM products p WHERE p.category_id = c.id) as product_count
               FROM categories c ORDER BY c.name"""
        )

    @staticmethod
    def get_by_id(category_id: int) -> dict | None:
        """Get a single category by ID."""
        return db.execute_one("SELECT * FROM categories WHERE id = ?", (category_id,))

    @staticmethod
    def create(name: str, description: str = "") -> int | None:
        """Create a new category. Returns the new ID."""
        try:
            return db.execute_insert(
                "INSERT INTO categories (name, description) VALUES (?, ?)",
                (name.strip(), description.strip())
            )
        except Exception as e:
            print(f"[ERROR] Failed to create category: {e}")
            return None

    @staticmethod
    def update(category_id: int, name: str, description: str = "") -> bool:
        """Update an existing category."""
        affected = db.execute_update(
            "UPDATE categories SET name = ?, description = ? WHERE id = ?",
            (name.strip(), description.strip(), category_id)
        )
        return affected > 0

    @staticmethod
    def delete(category_id: int) -> bool:
        """Delete a category (products will have category_id set to NULL)."""
        affected = db.execute_update(
            "DELETE FROM categories WHERE id = ?", (category_id,)
        )
        return affected > 0

    @staticmethod
    def search(query: str) -> list:
        """Search categories by name."""
        return db.execute_query(
            """SELECT c.*, 
                      (SELECT COUNT(*) FROM products p WHERE p.category_id = c.id) as product_count
               FROM categories c WHERE c.name LIKE ? ORDER BY c.name""",
            (f"%{query}%",)
        )

    @staticmethod
    def get_names_map() -> dict:
        """Get {id: name} mapping for dropdowns."""
        cats = db.execute_query("SELECT id, name FROM categories ORDER BY name")
        return {c['id']: c['name'] for c in cats}


class ProductService:
    """Business logic for product management."""

    @staticmethod
    def get_all(include_inactive: bool = False) -> list:
        """Get all products with category names."""
        where = "" if include_inactive else "WHERE p.is_active = 1"
        return db.execute_query(
            f"""SELECT p.*, COALESCE(c.name, '-') as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                {where}
                ORDER BY p.name"""
        )

    @staticmethod
    def get_by_id(product_id: int) -> dict | None:
        """Get a single product by ID."""
        return db.execute_one(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.id = ?""",
            (product_id,)
        )

    @staticmethod
    def get_by_barcode(barcode: str) -> dict | None:
        """Find a product by barcode."""
        return db.execute_one(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.barcode = ? AND p.is_active = 1""",
            (barcode.strip(),)
        )

    @staticmethod
    def create(name: str, barcode: str = "", category_id: int = None,
               purchase_price: float = 0, selling_price: float = 0,
               quantity: int = 0, min_quantity: int = None,
               image_path: str = "", description: str = "") -> int | None:
        """Create a new product. Returns the new ID."""
        try:
            # Auto-generate barcode if empty
            if not barcode or not barcode.strip():
                barcode = ProductService.generate_barcode()

            if min_quantity is None:
                min_quantity = DEFAULT_MIN_QUANTITY

            return db.execute_insert(
                """INSERT INTO products 
                   (name, barcode, category_id, purchase_price, selling_price,
                    quantity, min_quantity, image_path, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (name.strip(), barcode.strip(), category_id,
                 purchase_price, selling_price, quantity,
                 min_quantity, image_path, description.strip())
            )
        except Exception as e:
            print(f"[ERROR] Failed to create product: {e}")
            return None

    @staticmethod
    def update(product_id: int, **kwargs) -> bool:
        """Update product fields dynamically."""
        allowed_fields = [
            'name', 'barcode', 'category_id', 'purchase_price',
            'selling_price', 'quantity', 'min_quantity',
            'image_path', 'description', 'is_active'
        ]
        
        updates = []
        params = []
        
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                params.append(kwargs[field])

        if not updates:
            return False

        updates.append("updated_at = datetime('now', 'localtime')")
        params.append(product_id)

        query = f"UPDATE products SET {', '.join(updates)} WHERE id = ?"
        affected = db.execute_update(query, tuple(params))
        return affected > 0

    @staticmethod
    def delete(product_id: int) -> bool:
        """Soft delete a product (set is_active = 0)."""
        affected = db.execute_update(
            "UPDATE products SET is_active = 0, updated_at = datetime('now', 'localtime') WHERE id = ?",
            (product_id,)
        )
        return affected > 0

    @staticmethod
    def hard_delete(product_id: int) -> bool:
        """Permanently delete a product."""
        affected = db.execute_update(
            "DELETE FROM products WHERE id = ?", (product_id,)
        )
        return affected > 0

    @staticmethod
    def search(query: str) -> list:
        """Search products by name or barcode."""
        return db.execute_query(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.is_active = 1 AND (p.name LIKE ? OR p.barcode LIKE ?)
               ORDER BY p.name""",
            (f"%{query}%", f"%{query}%")
        )

    @staticmethod
    def get_by_category(category_id: int) -> list:
        """Get all products in a specific category."""
        return db.execute_query(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.category_id = ? AND p.is_active = 1
               ORDER BY p.name""",
            (category_id,)
        )

    @staticmethod
    def get_low_stock() -> list:
        """Get products where quantity <= min_quantity."""
        return db.execute_query(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.is_active = 1 AND p.quantity <= p.min_quantity
               ORDER BY p.quantity ASC"""
        )

    @staticmethod
    def get_out_of_stock() -> list:
        """Get products with zero quantity."""
        return db.execute_query(
            """SELECT p.*, COALESCE(c.name, '-') as category_name
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.is_active = 1 AND p.quantity = 0
               ORDER BY p.name"""
        )

    @staticmethod
    def update_quantity(product_id: int, qty_change: int) -> bool:
        """
        Update product quantity (positive for add, negative for subtract).
        Prevents negative stock.
        """
        product = db.execute_one(
            "SELECT quantity FROM products WHERE id = ?", (product_id,)
        )
        if not product:
            return False

        new_qty = product['quantity'] + qty_change
        if new_qty < 0:
            return False

        affected = db.execute_update(
            "UPDATE products SET quantity = ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
            (new_qty, product_id)
        )
        return affected > 0

    @staticmethod
    def generate_barcode() -> str:
        """Generate a unique barcode."""
        while True:
            # Format: PRO-XXXXXXXX (8 random digits)
            code = ''.join(random.choices(string.digits, k=8))
            barcode = f"{BARCODE_PREFIX}-{code}"
            
            # Check uniqueness
            existing = db.execute_one(
                "SELECT id FROM products WHERE barcode = ?", (barcode,)
            )
            if not existing:
                return barcode

    @staticmethod
    def get_count() -> int:
        """Get total active product count."""
        result = db.execute_one(
            "SELECT COUNT(*) as count FROM products WHERE is_active = 1"
        )
        return result['count'] if result else 0

    @staticmethod
    def get_total_stock_value() -> float:
        """Get total stock value (quantity * purchase_price)."""
        result = db.execute_one(
            """SELECT COALESCE(SUM(quantity * purchase_price), 0) as total
               FROM products WHERE is_active = 1"""
        )
        return result['total'] if result else 0

    @staticmethod
    def get_inventory_summary() -> dict:
        """Get inventory statistics summary."""
        total = db.execute_one(
            "SELECT COUNT(*) as count FROM products WHERE is_active = 1"
        )
        low = db.execute_one(
            """SELECT COUNT(*) as count FROM products 
               WHERE is_active = 1 AND quantity <= min_quantity AND quantity > 0"""
        )
        out = db.execute_one(
            "SELECT COUNT(*) as count FROM products WHERE is_active = 1 AND quantity = 0"
        )
        value = db.execute_one(
            "SELECT COALESCE(SUM(quantity * purchase_price), 0) as total FROM products WHERE is_active = 1"
        )

        return {
            'total_products': total['count'] if total else 0,
            'low_stock': low['count'] if low else 0,
            'out_of_stock': out['count'] if out else 0,
            'total_value': value['total'] if value else 0,
        }

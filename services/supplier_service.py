# -*- coding: utf-8 -*-
"""
PRONET - Supplier Service
خدمة إدارة الموردين والديون
"""

from database.db_manager import db


class SupplierService:
    """Business logic for supplier management."""

    @staticmethod
    def get_all() -> list:
        """Get all suppliers ordered by name."""
        return db.execute_query("SELECT * FROM suppliers ORDER BY name")

    @staticmethod
    def get_by_id(supplier_id: int) -> dict | None:
        """Get a single supplier by ID."""
        return db.execute_one("SELECT * FROM suppliers WHERE id = ?", (supplier_id,))

    @staticmethod
    def create(name: str, phone: str = "", address: str = "", 
               balance: float = 0.0, notes: str = "") -> int | None:
        """Create a new supplier."""
        try:
            return db.execute_insert(
                """INSERT INTO suppliers (name, phone, address, balance, notes)
                   VALUES (?, ?, ?, ?, ?)""",
                (name.strip(), phone.strip(), address.strip(), balance, notes.strip())
            )
        except Exception as e:
            print(f"[ERROR] Failed to create supplier: {e}")
            return None

    @staticmethod
    def update(supplier_id: int, **kwargs) -> bool:
        """Update supplier fields."""
        allowed_fields = ['name', 'phone', 'address', 'balance', 'notes']
        updates = []
        params = []
        
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                params.append(kwargs[field])

        if not updates:
            return False

        updates.append("updated_at = datetime('now', 'localtime')")
        params.append(supplier_id)

        query = f"UPDATE suppliers SET {', '.join(updates)} WHERE id = ?"
        affected = db.execute_update(query, tuple(params))
        return affected > 0

    @staticmethod
    def delete(supplier_id: int) -> bool:
        """Delete a supplier."""
        affected = db.execute_update("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
        return affected > 0

    @staticmethod
    def search(query: str) -> list:
        """Search suppliers by name or phone."""
        return db.execute_query(
            "SELECT * FROM suppliers WHERE name LIKE ? OR phone LIKE ? ORDER BY name",
            (f"%{query}%", f"%{query}%")
        )

    @staticmethod
    def update_balance(supplier_id: int, amount: float) -> bool:
        """
        Update supplier balance. 
        amount can be positive (we owe them more) or negative (we paid them).
        """
        affected = db.execute_update(
            """UPDATE suppliers 
               SET balance = balance + ?, 
                   updated_at = datetime('now', 'localtime') 
               WHERE id = ?""",
            (amount, supplier_id)
        )
        return affected > 0

    @staticmethod
    def get_total_debt() -> float:
        """Get total debt we owe to all suppliers (positive balance = our debt)."""
        result = db.execute_one("SELECT COALESCE(SUM(balance), 0) as total FROM suppliers WHERE balance > 0")
        return result['total'] if result else 0.0

    @staticmethod
    def add_payment(supplier_id: int, amount: float, user_id: int) -> bool:
        """
        Record a debt payment TO a supplier.
        Updates supplier balance AND creates a treasury expense record atomically.
        """
        supplier = SupplierService.get_by_id(supplier_id)
        if not supplier:
            return False

        queries = [
            (
                "UPDATE suppliers SET balance = balance - ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
                (amount, supplier_id)
            ),
            (
                """INSERT INTO treasury (transaction_type, amount, description, category, reference_type, reference_id, user_id)
                   VALUES ('expense', ?, ?, 'debt_payment', 'supplier_payment', ?, ?)""",
                (amount, f"Debt payment to: {supplier['name']}", supplier_id, user_id)
            )
        ]
        return db.execute_transaction(queries)

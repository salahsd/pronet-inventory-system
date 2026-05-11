# -*- coding: utf-8 -*-
"""
PRONET - Customer Service
خدمة إدارة العملاء والديون
"""

from database.db_manager import db


class CustomerService:
    """Business logic for customer management."""

    @staticmethod
    def get_all() -> list:
        """Get all customers ordered by name."""
        return db.execute_query("SELECT * FROM customers ORDER BY name")

    @staticmethod
    def get_by_id(customer_id: int) -> dict | None:
        """Get a single customer by ID."""
        return db.execute_one("SELECT * FROM customers WHERE id = ?", (customer_id,))

    @staticmethod
    def create(name: str, phone: str = "", address: str = "", 
               balance: float = 0.0, notes: str = "") -> int | None:
        """Create a new customer."""
        try:
            return db.execute_insert(
                """INSERT INTO customers (name, phone, address, balance, notes)
                   VALUES (?, ?, ?, ?, ?)""",
                (name.strip(), phone.strip(), address.strip(), balance, notes.strip())
            )
        except Exception as e:
            print(f"[ERROR] Failed to create customer: {e}")
            return None

    @staticmethod
    def update(customer_id: int, **kwargs) -> bool:
        """Update customer fields."""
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
        params.append(customer_id)

        query = f"UPDATE customers SET {', '.join(updates)} WHERE id = ?"
        affected = db.execute_update(query, tuple(params))
        return affected > 0

    @staticmethod
    def delete(customer_id: int) -> bool:
        """Delete a customer."""
        affected = db.execute_update("DELETE FROM customers WHERE id = ?", (customer_id,))
        return affected > 0

    @staticmethod
    def search(query: str) -> list:
        """Search customers by name or phone."""
        return db.execute_query(
            "SELECT * FROM customers WHERE name LIKE ? OR phone LIKE ? ORDER BY name",
            (f"%{query}%", f"%{query}%")
        )

    @staticmethod
    def update_balance(customer_id: int, amount: float) -> bool:
        """
        Update customer balance. 
        amount can be positive (increase debt) or negative (pay debt).
        """
        affected = db.execute_update(
            """UPDATE customers 
               SET balance = balance + ?, 
                   updated_at = datetime('now', 'localtime') 
               WHERE id = ?""",
            (amount, customer_id)
        )
        return affected > 0

    @staticmethod
    def get_total_debt() -> float:
        """Get total debt owed by all customers (positive balance = debt to us)."""
        result = db.execute_one("SELECT COALESCE(SUM(balance), 0) as total FROM customers WHERE balance > 0")
        return result['total'] if result else 0.0

    @staticmethod
    def add_payment(customer_id: int, amount: float, user_id: int) -> bool:
        """
        Record a debt payment from a customer.
        Updates customer balance AND creates a treasury income record atomically.
        """
        customer = CustomerService.get_by_id(customer_id)
        if not customer:
            return False

        queries = [
            (
                "UPDATE customers SET balance = balance - ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
                (amount, customer_id)
            ),
            (
                """INSERT INTO treasury (transaction_type, amount, description, category, reference_type, reference_id, user_id)
                   VALUES ('income', ?, ?, 'debt_payment', 'customer_payment', ?, ?)""",
                (amount, f"Debt payment from: {customer['name']}", customer_id, user_id)
            )
        ]
        return db.execute_transaction(queries)

# -*- coding: utf-8 -*-
"""
PRONET - Purchase Service
خدمة المشتريات وإدارة فواتير الموردين
"""

import uuid
from datetime import datetime

from database.db_manager import db


class PurchaseService:
    """Business logic for purchase management and stock replenishment."""

    @staticmethod
    def generate_invoice_number() -> str:
        """Generate a unique purchase invoice number (e.g., PUR-20231025-XXXX)."""
        date_str = datetime.now().strftime("%Y%m%d")
        unique_id = str(uuid.uuid4().hex)[:4].upper()
        return f"PUR-{date_str}-{unique_id}"

    @staticmethod
    def create_purchase(user_id: int, items: list[dict], supplier_id: int = None, 
                        discount: float = 0, payment_method: str = "cash", 
                        amount_paid: float = None) -> int | None:
        """
        Create a new purchase invoice, increase stock, and register treasury transaction.
        
        Args:
            user_id: ID of the user creating the purchase
            items: List of dicts with keys: 'product_id', 'quantity', 'unit_price' (purchase price)
            supplier_id: Optional ID of the supplier
            discount: Discount amount received from supplier
            payment_method: 'cash', 'card', 'cheque', 'credit'
            amount_paid: Amount actually paid to supplier
            
        Returns:
            New Invoice ID or None on failure.
        """
        if not items:
            return None

        # Calculate totals
        total_amount = 0
        for item in items:
            total_amount += item['quantity'] * item['unit_price']
            
        net_amount = total_amount - discount
        if amount_paid is None:
            amount_paid = net_amount

        invoice_number = PurchaseService.generate_invoice_number()

        # Start transaction
        try:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                
                # 1. Create Invoice
                cursor.execute(
                    """INSERT INTO invoices 
                       (invoice_number, invoice_type, user_id, supplier_id, 
                        total_amount, discount, net_amount, paid_amount, remaining_amount, payment_method)
                       VALUES (?, 'purchase', ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (invoice_number, user_id, supplier_id, total_amount, discount, 
                     net_amount, amount_paid, net_amount - amount_paid, payment_method)
                )
                invoice_id = cursor.lastrowid

                # 2. Add Invoice Items & Increase Stock
                for item in items:
                    prod_id = item['product_id']
                    qty = item['quantity']
                    unit_price = item['unit_price']  # This is the new purchase price
                    item_total = qty * unit_price
                    
                    # Fetch product name
                    cursor.execute("SELECT name FROM products WHERE id = ?", (prod_id,))
                    p_name_row = cursor.fetchone()
                    p_name = p_name_row['name'] if p_name_row else 'Unknown'
                    # Cost price is the same as unit price for purchases
                    p_cost = unit_price

                    # Insert invoice item
                    cursor.execute(
                        """INSERT INTO invoice_items 
                           (invoice_id, product_id, product_name, quantity, unit_price, cost_price, total_price)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (invoice_id, prod_id, p_name, qty, unit_price, p_cost, item_total)
                    )

                    # Increase stock and optionally update product purchase price
                    # We update the purchase_price to the latest one paid
                    cursor.execute(
                        """UPDATE products 
                           SET quantity = quantity + ?,
                               purchase_price = ?,
                               updated_at = datetime('now', 'localtime') 
                           WHERE id = ?""",
                        (qty, unit_price, prod_id)
                    )

                # 3. Register Treasury Transaction (if payment made - expense)
                if amount_paid > 0:
                    desc = f"Purchase Invoice: {invoice_number}"
                    cursor.execute(
                        """INSERT INTO treasury 
                           (transaction_type, amount, description, user_id, reference_id)
                           VALUES ('expense', ?, ?, ?, ?)""",
                        (amount_paid, desc, user_id, invoice_id)
                    )

                # 4. Update Supplier Balance if there is debt
                remaining = net_amount - amount_paid
                if supplier_id is not None and remaining > 0:
                    cursor.execute(
                        """UPDATE suppliers 
                           SET balance = balance + ?, 
                               updated_at = datetime('now', 'localtime') 
                           WHERE id = ?""",
                        (remaining, supplier_id)
                    )

                conn.commit()
                return invoice_id

        except Exception as e:
            print(f"[ERROR] Failed to create purchase: {e}")
            return None

    @staticmethod
    def get_recent_purchases(limit: int = 50) -> list:
        """Get recent purchase invoices."""
        return db.execute_query(
            """SELECT i.*, 
                      u.username,
                      COALESCE(s.name, 'Unknown Supplier') as supplier_name
               FROM invoices i
               LEFT JOIN users u ON i.user_id = u.id
               LEFT JOIN suppliers s ON i.supplier_id = s.id
               WHERE i.invoice_type = 'purchase'
               ORDER BY i.created_at DESC LIMIT ?""",
            (limit,)
        )

    @staticmethod
    def get_monthly_purchases_total() -> float:
        """Get total net amount of purchases for the current month."""
        month_start = datetime.now().replace(day=1).strftime("%Y-%m-%d")
        result = db.execute_one(
            """SELECT COALESCE(SUM(net_amount), 0) as total 
               FROM invoices 
               WHERE invoice_type = 'purchase' AND DATE(created_at) >= ?""",
            (month_start,)
        )
        return result['total'] if result else 0.0

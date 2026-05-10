# -*- coding: utf-8 -*-
"""
PRONET - Sales Service
خدمة المبيعات وإدارة الفواتير (نقطة البيع)
"""

import uuid
from datetime import datetime

from database.db_manager import db
from services.product_service import ProductService


class SalesService:
    """Business logic for sales management and POS operations."""

    @staticmethod
    def generate_invoice_number() -> str:
        """Generate a unique invoice number (e.g., INV-20231025-XXXX)."""
        date_str = datetime.now().strftime("%Y%m%d")
        unique_id = str(uuid.uuid4().hex)[:4].upper()
        return f"INV-{date_str}-{unique_id}"

    @staticmethod
    def create_sale(user_id: int, items: list[dict], customer_id: int = None, 
                    discount: float = 0, payment_method: str = "cash", 
                    amount_paid: float = None) -> int | None:
        """
        Create a new sale invoice, deduct stock, and register treasury transaction.
        
        Args:
            user_id: ID of the user creating the sale
            items: List of dicts with keys: 'product_id', 'quantity', 'unit_price'
            customer_id: Optional ID of the customer
            discount: Discount amount
            payment_method: 'cash', 'card', 'cheque', 'credit'
            amount_paid: Amount actually paid by customer
            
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

        invoice_number = SalesService.generate_invoice_number()

        # Start a transaction to ensure atomicity
        try:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                
                # 1. Create Invoice
                cursor.execute(
                    """INSERT INTO invoices 
                       (invoice_number, invoice_type, user_id, customer_id, 
                        total_amount, discount, net_amount, paid_amount, remaining_amount, payment_method)
                       VALUES (?, 'sale', ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (invoice_number, user_id, customer_id, total_amount, discount, 
                     net_amount, amount_paid, net_amount - amount_paid, payment_method)
                )
                invoice_id = cursor.lastrowid

                # 2. Add Invoice Items & Deduct Stock
                for item in items:
                    prod_id = item['product_id']
                    qty = item['quantity']
                    unit_price = item['unit_price']
                    item_total = qty * unit_price
                    
                    # Fetch product details (name and current purchase price)
                    cursor.execute("SELECT name, purchase_price FROM products WHERE id = ?", (prod_id,))
                    p_row = cursor.fetchone()
                    p_name = p_row['name'] if p_row else 'Unknown'
                    p_cost = p_row['purchase_price'] if p_row else 0.0

                    # Insert invoice item
                    cursor.execute(
                        """INSERT INTO invoice_items 
                           (invoice_id, product_id, product_name, quantity, unit_price, cost_price, total_price)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (invoice_id, prod_id, p_name, qty, unit_price, p_cost, item_total)
                    )

                    # Deduct stock
                    cursor.execute(
                        """UPDATE products 
                           SET quantity = quantity - ?, 
                               updated_at = datetime('now', 'localtime') 
                           WHERE id = ?""",
                        (qty, prod_id)
                    )

                # 3. Register Treasury Transaction (if payment made)
                if amount_paid > 0:
                    desc = f"Sale Invoice: {invoice_number}"
                    cursor.execute(
                        """INSERT INTO treasury 
                           (transaction_type, amount, description, user_id, reference_id)
                           VALUES ('income', ?, ?, ?, ?)""",
                        (amount_paid, desc, user_id, invoice_id)
                    )

                # 4. Update Customer Balance if there is debt
                remaining = net_amount - amount_paid
                if customer_id is not None and remaining > 0:
                    cursor.execute(
                        """UPDATE customers 
                           SET balance = balance + ?, 
                               updated_at = datetime('now', 'localtime') 
                           WHERE id = ?""",
                        (remaining, customer_id)
                    )

                conn.commit()
                return invoice_id

        except Exception as e:
            print(f"[ERROR] Failed to create sale: {e}")
            return None

    @staticmethod
    def get_invoice_details(invoice_id: int) -> dict | None:
        """Get full details of an invoice including items."""
        invoice = db.execute_one(
            """SELECT i.*, 
                      u.username, u.full_name as user_name,
                      c.name as customer_name
               FROM invoices i
               LEFT JOIN users u ON i.user_id = u.id
               LEFT JOIN customers c ON i.customer_id = c.id
               WHERE i.id = ? AND i.invoice_type = 'sale'""",
            (invoice_id,)
        )
        
        if not invoice:
            return None

        items = db.execute_query(
            """SELECT ii.*, p.name as product_name, p.barcode
               FROM invoice_items ii
               LEFT JOIN products p ON ii.product_id = p.id
               WHERE ii.invoice_id = ?""",
            (invoice_id,)
        )
        
        invoice['items'] = items
        return invoice

    @staticmethod
    def get_recent_sales(limit: int = 50) -> list:
        """Get recent sale invoices."""
        return db.execute_query(
            """SELECT i.*, 
                      u.username,
                      COALESCE(c.name, 'Walk-in Customer') as customer_name
               FROM invoices i
               LEFT JOIN users u ON i.user_id = u.id
               LEFT JOIN customers c ON i.customer_id = c.id
               WHERE i.invoice_type = 'sale'
               ORDER BY i.created_at DESC LIMIT ?""",
            (limit,)
        )

    @staticmethod
    def get_todays_sales_total() -> float:
        """Get total net amount of sales for today."""
        today = datetime.now().strftime("%Y-%m-%d")
        result = db.execute_one(
            """SELECT COALESCE(SUM(net_amount), 0) as total 
               FROM invoices 
               WHERE invoice_type = 'sale' AND DATE(created_at) = ?""",
            (today,)
        )
        return result['total'] if result else 0.0

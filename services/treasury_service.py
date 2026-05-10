# -*- coding: utf-8 -*-
"""
PRONET - Treasury Service
خدمة الخزينة وإدارة المصاريف والمداخيل
"""

from database.db_manager import db


class TreasuryService:
    """Business logic for treasury (cash flow) management."""

    @staticmethod
    def get_all(limit: int = 100) -> list:
        """Get recent treasury transactions."""
        return db.execute_query(
            """SELECT t.*, u.username as user_name
               FROM treasury t
               LEFT JOIN users u ON t.user_id = u.id
               ORDER BY t.created_at DESC LIMIT ?""",
            (limit,)
        )

    @staticmethod
    def get_balance() -> float:
        """Get current treasury balance (Total Income - Total Expense)."""
        result = db.execute_one(
            """SELECT COALESCE(SUM(
                   CASE WHEN transaction_type = 'income' THEN amount
                        ELSE -amount END
               ), 0) as balance FROM treasury"""
        )
        return result['balance'] if result else 0.0

    @staticmethod
    def add_transaction(transaction_type: str, amount: float, description: str, 
                        user_id: int, category: str = "general", 
                        reference_type: str = "", reference_id: int = None) -> int | None:
        """
        Add a new transaction to the treasury.
        transaction_type must be 'income' or 'expense'.
        """
        if transaction_type not in ['income', 'expense']:
            print(f"[ERROR] Invalid transaction type: {transaction_type}")
            return None
            
        if amount <= 0:
            print("[ERROR] Amount must be positive")
            return None

        try:
            return db.execute_insert(
                """INSERT INTO treasury 
                   (transaction_type, amount, description, category, 
                    reference_type, reference_id, user_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (transaction_type, amount, description.strip(), category, 
                 reference_type, reference_id, user_id)
            )
        except Exception as e:
            print(f"[ERROR] Failed to add treasury transaction: {e}")
            return None

    @staticmethod
    def get_summary_by_date(start_date: str, end_date: str) -> dict:
        """Get income/expense summary for a date range (YYYY-MM-DD)."""
        result = db.execute_one(
            """SELECT 
                   COALESCE(SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE 0 END), 0) as total_income,
                   COALESCE(SUM(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END), 0) as total_expense
               FROM treasury 
               WHERE DATE(created_at) BETWEEN ? AND ?""",
            (start_date, end_date)
        )
        if not result:
            return {'total_income': 0, 'total_expense': 0, 'net': 0}
            
        income = result['total_income']
        expense = result['total_expense']
        return {
            'total_income': income,
            'total_expense': expense,
            'net': income - expense
        }

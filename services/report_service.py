# -*- coding: utf-8 -*-
"""
PRONET - Report Service
خدمة التقارير وتحليل البيانات
"""

from database.db_manager import db


class ReportService:
    """Business logic for generating report data."""

    @staticmethod
    def get_sales_report(start_date: str, end_date: str) -> list:
        """
        Get detailed sales within a date range.
        Dates should be formatted as YYYY-MM-DD.
        """
        # Append time to include the full end day
        end_date_full = f"{end_date} 23:59:59"
        start_date_full = f"{start_date} 00:00:00"

        return db.execute_query(
            """SELECT i.invoice_number, i.created_at, u.username as cashier,
                      c.name as customer, i.total_amount, i.discount, 
                      i.net_amount, i.paid_amount, i.payment_method
               FROM invoices i
               LEFT JOIN users u ON i.user_id = u.id
               LEFT JOIN customers c ON i.customer_id = c.id
               WHERE i.invoice_type = 'sale' 
               AND i.created_at BETWEEN ? AND ?
               ORDER BY i.created_at DESC""",
            (start_date_full, end_date_full)
        )

    @staticmethod
    def get_purchases_report(start_date: str, end_date: str) -> list:
        """Get detailed purchases within a date range."""
        end_date_full = f"{end_date} 23:59:59"
        start_date_full = f"{start_date} 00:00:00"

        return db.execute_query(
            """SELECT i.invoice_number, i.created_at, u.username as user,
                      s.name as supplier, i.total_amount, i.discount, 
                      i.net_amount, i.paid_amount, i.payment_method
               FROM invoices i
               LEFT JOIN users u ON i.user_id = u.id
               LEFT JOIN suppliers s ON i.supplier_id = s.id
               WHERE i.invoice_type = 'purchase' 
               AND i.created_at BETWEEN ? AND ?
               ORDER BY i.created_at DESC""",
            (start_date_full, end_date_full)
        )

    @staticmethod
    def get_inventory_report() -> list:
        """Get current inventory status for all active products."""
        return db.execute_query(
            """SELECT p.barcode, p.name, c.name as category, 
                      p.quantity, p.purchase_price, p.selling_price,
                      (p.quantity * p.purchase_price) as total_value
               FROM products p
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.is_active = 1
               ORDER BY p.name"""
        )

    @staticmethod
    def get_profit_loss_summary(start_date: str, end_date: str) -> dict:
        """
        Calculate total sales, costs, discounts, expenses, and net profit.
        """
        end_date_full = f"{end_date} 23:59:59"
        start_date_full = f"{start_date} 00:00:00"

        # 1. Total Net Sales
        sales_data = db.execute_one(
            """SELECT COALESCE(SUM(net_amount), 0) as total 
               FROM invoices 
               WHERE invoice_type = 'sale' AND created_at BETWEEN ? AND ?""",
            (start_date_full, end_date_full)
        )
        total_sales = sales_data['total'] if sales_data else 0.0

        # 2. Cost of Goods Sold (COGS)
        cogs_data = db.execute_one(
            """SELECT COALESCE(SUM(ii.cost_price * ii.quantity), 0) as cogs
               FROM invoice_items ii
               JOIN invoices i ON ii.invoice_id = i.id
               WHERE i.invoice_type = 'sale' AND i.created_at BETWEEN ? AND ?""",
            (start_date_full, end_date_full)
        )
        cogs = cogs_data['cogs'] if cogs_data else 0.0

        # Gross Profit = Total Sales - COGS
        gross_profit = total_sales - cogs

        # 3. Manual Expenses from Treasury (excluding purchases which are inventory)
        expenses_data = db.execute_one(
            """SELECT COALESCE(SUM(amount), 0) as total_expense
               FROM treasury 
               WHERE transaction_type = 'expense' 
               AND category = 'manual'
               AND created_at BETWEEN ? AND ?""",
            (start_date_full, end_date_full)
        )
        manual_expenses = expenses_data['total_expense'] if expenses_data else 0.0

        # 4. Manual Income from Treasury (e.g. external funding, not sales)
        income_data = db.execute_one(
            """SELECT COALESCE(SUM(amount), 0) as total_income
               FROM treasury 
               WHERE transaction_type = 'income' 
               AND category = 'manual'
               AND created_at BETWEEN ? AND ?""",
            (start_date_full, end_date_full)
        )
        manual_incomes = income_data['total_income'] if income_data else 0.0

        # Net Profit
        net_profit = gross_profit - manual_expenses + manual_incomes

        return {
            'total_sales': total_sales,
            'cogs': cogs,
            'gross_profit': gross_profit,
            'manual_expenses': manual_expenses,
            'manual_incomes': manual_incomes,
            'net_profit': net_profit
        }

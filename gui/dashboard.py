# -*- coding: utf-8 -*-
"""
PRONET - Dashboard Screen
لوحة التحكم الرئيسية مع إحصائيات وبطاقات
"""

import customtkinter as ctk
from datetime import datetime, timedelta

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import i18n, t
from database.db_manager import db
from services.auth_service import AuthService
from utils.validators import format_currency


class StatCard(ctk.CTkFrame):
    """A single statistics card with icon, value, and label."""

    def __init__(self, master, icon: str, title: str, value: str,
                 color: str = COLORS["primary"], **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs
        )
        self.configure(height=120)

        # Color accent bar (top)
        accent = ctk.CTkFrame(self, fg_color=color, height=3, corner_radius=2)
        accent.pack(fill="x", padx=20, pady=(12, 0))

        # Content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=18, pady=(8, 15))

        # Icon + Title row
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x")

        icon_label = ctk.CTkLabel(
            header, text=icon,
            font=ctk.CTkFont(size=24)
        )
        icon_label.pack(side="left")

        title_label = ctk.CTkLabel(
            header, text=title,
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        title_label.pack(side="left", padx=(8, 0))

        # Value
        self.value_label = ctk.CTkLabel(
            content, text=value,
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self.value_label.pack(fill="x", pady=(5, 0))

    def update_value(self, value: str):
        """Update the displayed value."""
        self.value_label.configure(text=value)


class DashboardScreen(ctk.CTkFrame):
    """
    Main dashboard with:
    - Welcome message
    - KPI stat cards (sales, products, customers, low stock)
    - Recent transactions table
    - Quick action buttons
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self._load_data()

    def _create_widgets(self):
        """Build the dashboard layout."""
        # ── Scrollable content ──
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["primary"],
        )
        scroll.pack(fill="both", expand=True, padx=15, pady=10)

        # ── Welcome Banner ──
        user = AuthService.get_current_user()
        user_name = user['full_name'] if user else "User"

        welcome_frame = ctk.CTkFrame(
            scroll,
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"]
        )
        welcome_frame.pack(fill="x", pady=(0, 15))

        welcome_inner = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        welcome_inner.pack(fill="x", padx=25, pady=20)

        greeting = self._get_greeting()
        welcome_label = ctk.CTkLabel(
            welcome_inner,
            text=f"{greeting} 👋",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        welcome_label.pack(fill="x")

        name_label = ctk.CTkLabel(
            welcome_inner,
            text=user_name,
            font=ctk.CTkFont(size=16),
            text_color=COLORS["primary_light"],
            anchor="w"
        )
        name_label.pack(fill="x", pady=(2, 0))

        date_label = ctk.CTkLabel(
            welcome_inner,
            text=f"📅  {datetime.now().strftime('%A, %d %B %Y')}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        date_label.pack(fill="x", pady=(5, 0))

        # ── KPI Cards Row ──
        cards_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 15))

        # Configure grid columns for responsive layout
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1, uniform="cards")

        self.card_today_sales = StatCard(
            cards_frame,
            icon="💰",
            title=t("dashboard.today_sales"),
            value="0.00 " + CURRENCY_SYMBOL,
            color=COLORS["success"]
        )
        self.card_today_sales.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.card_total_products = StatCard(
            cards_frame,
            icon="📦",
            title=t("dashboard.total_products"),
            value="0",
            color=COLORS["info"]
        )
        self.card_total_products.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.card_total_customers = StatCard(
            cards_frame,
            icon="👥",
            title=t("dashboard.total_customers"),
            value="0",
            color=COLORS["primary"]
        )
        self.card_total_customers.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")

        self.card_low_stock = StatCard(
            cards_frame,
            icon="⚠️",
            title=t("dashboard.low_stock"),
            value="0",
            color=COLORS["warning"]
        )
        self.card_low_stock.grid(row=0, column=3, padx=5, pady=5, sticky="nsew")

        # ── Second Row: Monthly Sales + Profit ──
        cards_frame2 = ctk.CTkFrame(scroll, fg_color="transparent")
        cards_frame2.pack(fill="x", pady=(0, 15))

        for i in range(3):
            cards_frame2.grid_columnconfigure(i, weight=1, uniform="cards2")

        self.card_monthly_sales = StatCard(
            cards_frame2,
            icon="📊",
            title=t("dashboard.monthly_sales"),
            value="0.00 " + CURRENCY_SYMBOL,
            color="#7C4DFF"
        )
        self.card_monthly_sales.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.card_profit = StatCard(
            cards_frame2,
            icon="📈",
            title=t("dashboard.total_profit"),
            value="0.00 " + CURRENCY_SYMBOL,
            color=COLORS["success"]
        )
        self.card_profit.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.card_treasury = StatCard(
            cards_frame2,
            icon="🏦",
            title=t("treasury.total_balance"),
            value="0.00 " + CURRENCY_SYMBOL,
            color=COLORS["accent"]
        )
        self.card_treasury.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")

        # ── Recent Transactions ──
        recent_frame = ctk.CTkFrame(
            scroll,
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"]
        )
        recent_frame.pack(fill="x", pady=(0, 15))

        recent_header = ctk.CTkFrame(recent_frame, fg_color="transparent")
        recent_header.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            recent_header,
            text=f"🧾  {t('dashboard.recent_transactions')}",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        ).pack(side="left")

        # Transactions list
        self.transactions_frame = ctk.CTkFrame(recent_frame, fg_color="transparent")
        self.transactions_frame.pack(fill="x", padx=15, pady=(0, 15))

        self.empty_transactions_label = ctk.CTkLabel(
            self.transactions_frame,
            text=f"📭  {t('common.no_data')}",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        self.empty_transactions_label.pack(pady=20)

        # ── Quick Actions ──
        actions_frame = ctk.CTkFrame(
            scroll,
            fg_color=COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"]
        )
        actions_frame.pack(fill="x", pady=(0, 15))

        actions_header = ctk.CTkLabel(
            actions_frame,
            text="⚡  Quick Actions",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        actions_header.pack(fill="x", padx=20, pady=(15, 10))

        actions_grid = ctk.CTkFrame(actions_frame, fg_color="transparent")
        actions_grid.pack(fill="x", padx=15, pady=(0, 15))

        quick_actions = [
            ("🛒", t("sidebar.pos"), COLORS["success"], "pos"),
            ("📦", t("products.add"), COLORS["info"], "products"),
            ("🛍️", t("purchases.add"), COLORS["primary"], "purchases"),
            ("📈", t("reports.title"), "#7C4DFF", "reports"),
        ]

        for i, (icon, label, color, screen) in enumerate(quick_actions):
            actions_grid.grid_columnconfigure(i, weight=1, uniform="actions")
            btn = ctk.CTkButton(
                actions_grid,
                text=f"{icon}\n{label}",
                font=ctk.CTkFont(size=12),
                fg_color=color,
                hover_color=COLORS["primary_dark"],
                height=65,
                corner_radius=10,
                command=lambda s=screen: self._quick_navigate(s)
            )
            btn.grid(row=0, column=i, padx=5, pady=5, sticky="ew")

    def _get_greeting(self) -> str:
        """Get time-appropriate greeting."""
        hour = datetime.now().hour
        lang = i18n.get_language()

        if lang == "ar":
            if hour < 12:
                return "صباح الخير"
            elif hour < 18:
                return "مساء الخير"
            else:
                return "مساء النور"
        elif lang == "fr":
            if hour < 12:
                return "Bonjour"
            elif hour < 18:
                return "Bon après-midi"
            else:
                return "Bonsoir"
        else:
            if hour < 12:
                return "Good Morning"
            elif hour < 18:
                return "Good Afternoon"
            else:
                return "Good Evening"

    def _load_data(self):
        """Load dashboard statistics from database."""
        try:
            # Total products
            product_count = db.get_table_count("products")
            self.card_total_products.update_value(f"{product_count:,}")

            # Total customers
            customer_count = db.get_table_count("customers")
            self.card_total_customers.update_value(f"{customer_count:,}")

            # Low stock products
            low_stock = db.execute_query(
                "SELECT COUNT(*) as count FROM products WHERE quantity <= min_quantity AND is_active = 1"
            )
            low_count = low_stock[0]['count'] if low_stock else 0
            self.card_low_stock.update_value(f"{low_count}")

            # Today's sales
            today = datetime.now().strftime("%Y-%m-%d")
            today_sales = db.execute_one(
                """SELECT COALESCE(SUM(net_amount), 0) as total 
                   FROM invoices WHERE invoice_type = 'sale' 
                   AND DATE(created_at) = ?""",
                (today,)
            )
            today_total = today_sales['total'] if today_sales else 0
            self.card_today_sales.update_value(format_currency(today_total, CURRENCY_SYMBOL))

            # Monthly sales
            month_start = datetime.now().replace(day=1).strftime("%Y-%m-%d")
            monthly_sales = db.execute_one(
                """SELECT COALESCE(SUM(net_amount), 0) as total 
                   FROM invoices WHERE invoice_type = 'sale' 
                   AND DATE(created_at) >= ?""",
                (month_start,)
            )
            monthly_total = monthly_sales['total'] if monthly_sales else 0
            self.card_monthly_sales.update_value(format_currency(monthly_total, CURRENCY_SYMBOL))

            # Profit = (Selling price - Cost price) * quantity for sales only
            # MINUS total discounts given on sales
            profit_data = db.execute_one(
                """SELECT COALESCE(SUM(
                       (ii.unit_price - ii.cost_price) * ii.quantity
                   ), 0) as gross_profit
                   FROM invoice_items ii
                   JOIN invoices i ON ii.invoice_id = i.id
                   WHERE i.invoice_type = 'sale'"""
            )
            gross_profit = profit_data['gross_profit'] if profit_data else 0

            discount_data = db.execute_one(
                """SELECT COALESCE(SUM(discount), 0) as total_discount 
                   FROM invoices WHERE invoice_type = 'sale'"""
            )
            total_discount = discount_data['total_discount'] if discount_data else 0

            net_profit = gross_profit - total_discount
            self.card_profit.update_value(format_currency(net_profit, CURRENCY_SYMBOL))

            # Treasury balance
            treasury_data = db.execute_one(
                """SELECT COALESCE(SUM(
                       CASE WHEN transaction_type = 'income' THEN amount
                            ELSE -amount END
                   ), 0) as balance FROM treasury"""
            )
            treasury_bal = treasury_data['balance'] if treasury_data else 0
            self.card_treasury.update_value(format_currency(treasury_bal, CURRENCY_SYMBOL))

            # Recent transactions
            self._load_recent_transactions()

        except Exception as e:
            print(f"[ERROR] Failed to load dashboard data: {e}")

    def _load_recent_transactions(self):
        """Load last 5 transactions."""
        transactions = db.execute_query(
            """SELECT invoice_number, invoice_type, net_amount, 
                      payment_method, created_at
               FROM invoices ORDER BY created_at DESC LIMIT 5"""
        )

        if not transactions:
            return

        self.empty_transactions_label.pack_forget()

        for txn in transactions:
            row = ctk.CTkFrame(
                self.transactions_frame,
                fg_color=COLORS["bg_dark"],
                corner_radius=8,
                height=38
            )
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            # Type icon
            icon = "🟢" if txn['invoice_type'] == 'sale' else "🔴"
            ctk.CTkLabel(
                row, text=icon, font=ctk.CTkFont(size=14), width=30
            ).pack(side="left", padx=(10, 5))

            # Invoice number
            ctk.CTkLabel(
                row, text=txn['invoice_number'],
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_primary"],
                anchor="w"
            ).pack(side="left", padx=5)

            # Amount
            ctk.CTkLabel(
                row, text=format_currency(txn['net_amount'], CURRENCY_SYMBOL),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["success"] if txn['invoice_type'] == 'sale' else COLORS["danger"],
                anchor="e"
            ).pack(side="right", padx=(5, 10))

            # Date
            ctk.CTkLabel(
                row, text=txn['created_at'][:16] if txn['created_at'] else "",
                font=ctk.CTkFont(size=10),
                text_color=COLORS["text_secondary"],
                anchor="e"
            ).pack(side="right", padx=5)

    def _quick_navigate(self, screen_id):
        """Navigate to a screen from quick actions."""
        # Find the parent app and navigate
        parent = self.master
        while parent:
            if hasattr(parent, 'navigate_to'):
                parent.navigate_to(screen_id)
                break
            parent = getattr(parent, 'master', None)

    def refresh(self):
        """Reload all dashboard data."""
        self._load_data()

    def update_language(self):
        """Refresh when language changes."""
        # Rebuild dashboard
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self._load_data()

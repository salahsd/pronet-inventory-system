# -*- coding: utf-8 -*-
"""
PRONET - Inventory Management Screen
شاشة إدارة المخزون وتنبيهات النقص
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.product_service import ProductService
from gui.components.data_table import DataTable
from utils.validators import format_currency


class InventoryScreen(ctk.CTkFrame):
    """
    Inventory management screen with:
    - Stock overview stats
    - Filter tabs (All, Low Stock, Out of Stock)
    - Products table with stock status indicators
    - Quick quantity adjustment
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.current_filter = "all"
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        """Build the inventory screen layout."""
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"📋  {t('inventory.title')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # Refresh button
        ctk.CTkButton(
            header, text=f"🔄  {t('common.refresh')}",
            font=ctk.CTkFont(size=13),
            fg_color=COLORS["info"], hover_color=COLORS["primary_dark"],
            height=38, corner_radius=10, width=130,
            command=self.refresh
        ).pack(side="right")

        # ── Stats Row ──
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=15, pady=(0, 10))

        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)

        # Stat cards
        self.stat_total = self._create_stat_card(
            stats_frame, "📦", t("dashboard.total_products"), "0",
            COLORS["info"], 0
        )
        self.stat_in_stock = self._create_stat_card(
            stats_frame, "✅", t("inventory.in_stock"), "0",
            COLORS["success"], 1
        )
        self.stat_low = self._create_stat_card(
            stats_frame, "⚠️", t("inventory.low_stock"), "0",
            COLORS["warning"], 2
        )
        self.stat_out = self._create_stat_card(
            stats_frame, "🚫", t("inventory.out_of_stock"), "0",
            COLORS["danger"], 3
        )

        # ── Filter Tabs ──
        tabs_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabs_frame.pack(fill="x", padx=15, pady=(0, 10))

        self.tab_buttons = {}
        tabs = [
            ("all", f"📦  {t('dashboard.total_products')}", COLORS["info"]),
            ("low", f"⚠️  {t('inventory.low_stock')}", COLORS["warning"]),
            ("out", f"🚫  {t('inventory.out_of_stock')}", COLORS["danger"]),
        ]

        for tab_id, label, color in tabs:
            is_active = tab_id == self.current_filter
            btn = ctk.CTkButton(
                tabs_frame,
                text=label,
                font=ctk.CTkFont(size=12, weight="bold" if is_active else "normal"),
                fg_color=color if is_active else "transparent",
                hover_color=color,
                text_color="white" if is_active else COLORS["text_secondary"],
                border_width=1,
                border_color=color if is_active else COLORS["border"],
                height=35,
                corner_radius=8,
                command=lambda tid=tab_id: self._set_filter(tid)
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_buttons[tab_id] = (btn, color)

        # Search
        self.search_entry = ctk.CTkEntry(
            tabs_frame, height=35, font=ctk.CTkFont(size=12),
            placeholder_text=f"🔍  {t('common.search')}...",
            fg_color=COLORS["bg_card"], border_color=COLORS["border"],
            corner_radius=8, width=250
        )
        self.search_entry.pack(side="right")
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        # ── Stock Value Card ──
        value_card = ctk.CTkFrame(
            self, fg_color=COLORS["bg_card"], corner_radius=12,
            border_width=1, border_color=COLORS["primary"], height=50
        )
        value_card.pack(fill="x", padx=15, pady=(0, 10))
        value_card.pack_propagate(False)

        value_inner = ctk.CTkFrame(value_card, fg_color="transparent")
        value_inner.pack(expand=True, padx=20)

        ctk.CTkLabel(
            value_inner, text="💰  Total Stock Value:",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        ).pack(side="left")

        self.stock_value_label = ctk.CTkLabel(
            value_inner, text="0.00 " + CURRENCY_SYMBOL,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["success"]
        )
        self.stock_value_label.pack(side="left", padx=(10, 0))

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': t('common.id'), 'width': 45, 'anchor': 'center'},
            {'key': 'barcode', 'title': t('products.barcode'), 'width': 120, 'anchor': 'center'},
            {'key': 'name', 'title': t('inventory.product_name'), 'width': 220, 'anchor': 'w', 'expand': True},
            {'key': 'category_name', 'title': t('products.category'), 'width': 120, 'anchor': 'center'},
            {'key': 'quantity', 'title': t('inventory.current_qty'), 'width': 90, 'anchor': 'center'},
            {'key': 'min_quantity', 'title': t('inventory.min_qty'), 'width': 90, 'anchor': 'center'},
            {'key': 'status_display', 'title': t('inventory.status'), 'width': 110, 'anchor': 'center'},
            {'key': 'stock_value', 'title': "Value", 'width': 110, 'anchor': 'center'},
        ]

        self.table = DataTable(self, columns=columns, show_actions=False)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def _create_stat_card(self, parent, icon, title, value, color, col):
        """Create a statistics card for the top row."""
        card = ctk.CTkFrame(
            parent, fg_color=COLORS["bg_card"], corner_radius=12,
            border_width=1, border_color=COLORS["border"], height=75
        )
        card.grid(row=0, column=col, padx=5, pady=3, sticky="nsew")
        card.pack_propagate(False)

        # Color accent
        accent = ctk.CTkFrame(card, fg_color=color, height=3, corner_radius=2)
        accent.pack(fill="x", padx=15, pady=(10, 0))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(expand=True, padx=12)

        ctk.CTkLabel(
            inner, text=f"{icon}  {title}",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"], anchor="w"
        ).pack(fill="x")

        value_label = ctk.CTkLabel(
            inner, text=value,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        )
        value_label.pack(fill="x")

        return value_label

    def _set_filter(self, filter_id):
        """Switch between filter tabs."""
        self.current_filter = filter_id

        # Update button styles
        for tab_id, (btn, color) in self.tab_buttons.items():
            is_active = tab_id == filter_id
            btn.configure(
                fg_color=color if is_active else "transparent",
                text_color="white" if is_active else COLORS["text_secondary"],
                border_color=color if is_active else COLORS["border"],
                font=ctk.CTkFont(size=12, weight="bold" if is_active else "normal")
            )

        self._load_filtered_data()

    def _on_search(self):
        """Search within current filter."""
        self._load_filtered_data()

    def _load_filtered_data(self):
        """Load data based on current filter and search."""
        search_query = self.search_entry.get().strip()

        if self.current_filter == "low":
            data = ProductService.get_low_stock()
        elif self.current_filter == "out":
            data = ProductService.get_out_of_stock()
        else:
            data = ProductService.get_all()

        # Apply search filter
        if search_query:
            data = [
                d for d in data
                if search_query.lower() in d.get('name', '').lower()
                or search_query.lower() in d.get('barcode', '').lower()
            ]

        # Add status display and stock value
        for item in data:
            qty = item.get('quantity', 0)
            min_qty = item.get('min_quantity', 5)

            if qty == 0:
                item['status_display'] = f"🔴 {t('inventory.out_of_stock')}"
            elif qty <= min_qty:
                item['status_display'] = f"🟡 {t('inventory.low_stock')}"
            else:
                item['status_display'] = f"🟢 {t('inventory.in_stock')}"

            purchase_price = item.get('purchase_price', 0)
            item['stock_value'] = f"{qty * purchase_price:,.2f}"

        self.table.set_data(data)

    def refresh(self):
        """Reload all inventory data."""
        # Load data for current filter
        self._load_filtered_data()

        # Update stats
        summary = ProductService.get_inventory_summary()
        total = summary['total_products']
        low = summary['low_stock']
        out = summary['out_of_stock']
        in_stock = total - low - out

        self.stat_total.configure(text=f"{total:,}")
        self.stat_in_stock.configure(text=f"{in_stock:,}")
        self.stat_low.configure(text=f"{low}")
        self.stat_out.configure(text=f"{out}")

        # Stock value
        total_value = summary['total_value']
        self.stock_value_label.configure(text=format_currency(total_value, CURRENCY_SYMBOL))

    def update_language(self):
        """Rebuild on language change."""
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

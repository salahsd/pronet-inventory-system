# -*- coding: utf-8 -*-
"""
PRONET - Treasury Management Screen
شاشة إدارة الخزينة والمصاريف/المداخيل
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.treasury_service import TreasuryService
from services.auth_service import AuthService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message, show_confirm
from utils.validators import format_currency


class TransactionFormDialog(ctk.CTkToplevel):
    """Dialog for creating a new manual treasury transaction."""

    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save

        self.title("Add Transaction")
        self.geometry("450x450")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 450) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 450) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        container = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            container, text="🏦 Add Manual Transaction",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text_primary"]
        ).pack(pady=(20, 20))

        # Type
        ctk.CTkLabel(container, text="Type", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.type_var = ctk.StringVar(value="expense")
        type_menu = ctk.CTkOptionMenu(
            container, values=["expense", "income"], variable=self.type_var,
            height=35, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"]
        )
        type_menu.pack(fill="x", padx=30)

        # Amount
        ctk.CTkLabel(container, text="Amount", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.amount_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"])
        self.amount_ent.pack(fill="x", padx=30)

        # Description
        ctk.CTkLabel(container, text="Description", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.desc_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"])
        self.desc_ent.pack(fill="x", padx=30)

        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=(30, 20))

        ctk.CTkButton(
            btn_frame, text=t("common.cancel"), width=100, height=35,
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], command=self.destroy
        ).pack(side="left", expand=True, padx=5)

        ctk.CTkButton(
            btn_frame, text=t("common.save"), width=100, height=35,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            command=self._save
        ).pack(side="right", expand=True, padx=5)

    def _save(self):
        user = AuthService.get_current_user()
        if not user:
            return

        ttype = self.type_var.get()
        desc = self.desc_ent.get().strip()
        
        try:
            amount = float(self.amount_ent.get().strip())
        except ValueError:
            show_message(self, t("common.error"), "Invalid amount", "error")
            return

        if not desc:
            show_message(self, t("common.error"), "Description is required", "error")
            return

        res = TreasuryService.add_transaction(
            transaction_type=ttype,
            amount=amount,
            description=desc,
            user_id=user['id'],
            category="manual"
        )

        if res:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            show_message(self, t("common.error"), "Failed to save transaction", "error")


class TreasuryScreen(ctk.CTkFrame):
    """Screen for managing treasury and cash flow."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"🏦  {t('sidebar.treasury')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        ctk.CTkButton(
            header, text=f"➕ Add Transaction",
            font=ctk.CTkFont(weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=38, corner_radius=8,
            command=self._add_transaction
        ).pack(side="right")

        # ── Stats ──
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=10, pady=(0, 15))
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_columnconfigure(2, weight=1)

        # Current Balance
        b_card = ctk.CTkFrame(stats_frame, fg_color=COLORS["bg_card"], corner_radius=10, height=80)
        b_card.grid(row=0, column=0, padx=5, sticky="nsew")
        b_card.pack_propagate(False)
        ctk.CTkLabel(b_card, text=t("treasury.total_balance"), text_color=COLORS["text_secondary"]).pack(pady=(15, 0))
        self.bal_lbl = ctk.CTkLabel(b_card, text="0.00", font=ctk.CTkFont(size=22, weight="bold"), text_color=COLORS["accent"])
        self.bal_lbl.pack()

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': "ID", 'width': 50, 'anchor': 'center'},
            {'key': 'type_icon', 'title': "Type", 'width': 80, 'anchor': 'center'},
            {'key': 'amount_fmt', 'title': "Amount", 'width': 120, 'anchor': 'center'},
            {'key': 'description', 'title': "Description", 'width': 250, 'anchor': 'w', 'expand': True},
            {'key': 'user_name', 'title': "User", 'width': 100, 'anchor': 'center'},
            {'key': 'created_at', 'title': "Date", 'width': 150, 'anchor': 'center'}
        ]

        self.table = DataTable(self, columns=columns, show_actions=False)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def _add_transaction(self):
        TransactionFormDialog(self, on_save=self.refresh)

    def refresh(self):
        data = TreasuryService.get_all(limit=100)
        
        for d in data:
            d['amount_fmt'] = format_currency(d['amount'], CURRENCY_SYMBOL)
            d['created_at'] = d['created_at'][:16] if d['created_at'] else ""
            if d['transaction_type'] == 'income':
                d['type_icon'] = "🟢 Income"
            else:
                d['type_icon'] = "🔴 Expense"
                
        self.table.set_data(data)
        
        bal = TreasuryService.get_balance()
        self.bal_lbl.configure(text=format_currency(bal, CURRENCY_SYMBOL))

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

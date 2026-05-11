# -*- coding: utf-8 -*-
"""
PRONET - Customers Management Screen
شاشة إدارة العملاء
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.customer_service import CustomerService
from services.auth_service import AuthService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message, show_confirm
from utils.validators import format_currency


class CustomerFormDialog(ctk.CTkToplevel):
    """Dialog for creating or editing a customer."""

    def __init__(self, master, customer=None, on_save=None):
        super().__init__(master)
        self.customer = customer
        self.on_save = on_save

        title = t("customers.edit") if customer else t("customers.add")
        self.title(title)
        self.geometry("500x550")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center dialog
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 500) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 550) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        self._create_widgets()
        if self.customer:
            self._load_data()

    def _create_widgets(self):
        container = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        header = ctk.CTkLabel(
            container, text=t("customers.edit") if self.customer else t("customers.add"),
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text_primary"]
        )
        header.pack(pady=(20, 20))

        # Form Fields
        self.entries = {}
        fields = [
            ("name", t("customers.name"), "text"),
            ("phone", t("customers.phone"), "text"),
            ("address", t("customers.address"), "text"),
            ("balance", t("customers.balance") + " (Debt)", "number"),
            ("notes", t("customers.notes"), "text")
        ]

        for key, label, ftype in fields:
            lbl = ctk.CTkLabel(container, text=label, font=ctk.CTkFont(size=12), anchor="w")
            lbl.pack(fill="x", padx=30, pady=(10, 2))

            ent = ctk.CTkEntry(
                container, height=35,
                fg_color=COLORS["bg_dark"], border_color=COLORS["border"],
                corner_radius=6
            )
            ent.pack(fill="x", padx=30)
            self.entries[key] = ent

        if self.customer:
            self.entries["balance"].configure(state="disabled") # Prevent manual balance edit via form if it's managed by invoices
            # We'll allow it for now, but usually it's locked. Let's keep it enabled for corrections.
            self.entries["balance"].configure(state="normal")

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

    def _load_data(self):
        for key, ent in self.entries.items():
            ent.insert(0, str(self.customer.get(key, "")))

    def _save(self):
        data = {
            'name': self.entries["name"].get().strip(),
            'phone': self.entries["phone"].get().strip(),
            'address': self.entries["address"].get().strip(),
            'notes': self.entries["notes"].get().strip()
        }

        if not data['name']:
            show_message(self, t("common.error"), "Name is required", "error")
            return

        try:
            balance_str = self.entries["balance"].get().strip()
            data['balance'] = float(balance_str) if balance_str else 0.0
        except ValueError:
            show_message(self, t("common.error"), "Invalid balance value", "error")
            return

        success = False
        if self.customer:
            success = CustomerService.update(self.customer['id'], **data)
        else:
            cid = CustomerService.create(**data)
            success = cid is not None

        if success:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            show_message(self, t("common.error"), "Failed to save customer", "error")


class CustomersScreen(ctk.CTkFrame):
    """Screen for managing customers."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"👥  {t('sidebar.customers')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        self.search_entry = ctk.CTkEntry(
            btn_frame, placeholder_text=t("common.search") + "...",
            width=200, height=38, corner_radius=8
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_search)

        ctk.CTkButton(
            btn_frame, text=f"➕  {t('customers.add')}",
            font=ctk.CTkFont(weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=38, corner_radius=8,
            command=self._add_customer
        ).pack(side="left")

        # ── Stats ──
        stats_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10, height=60)
        stats_frame.pack(fill="x", padx=15, pady=(0, 15))
        stats_frame.pack_propagate(False)

        ctk.CTkLabel(stats_frame, text="💰 Total Customers Debt:", font=ctk.CTkFont(size=14)).pack(side="left", padx=20)
        self.total_debt_lbl = ctk.CTkLabel(stats_frame, text="0.00", font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["danger"])
        self.total_debt_lbl.pack(side="left", padx=10)

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': "ID", 'width': 50, 'anchor': 'center'},
            {'key': 'name', 'title': t("customers.name"), 'width': 200, 'anchor': 'w', 'expand': True},
            {'key': 'phone', 'title': t("customers.phone"), 'width': 120, 'anchor': 'center'},
            {'key': 'balance_fmt', 'title': t("customers.balance"), 'width': 120, 'anchor': 'center'},
            {'key': 'created_at', 'title': "Date Added", 'width': 150, 'anchor': 'center'}
        ]

        self.table = DataTable(self, columns=columns)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.table.on_edit = self._edit_customer
        self.table.on_delete = self._delete_customer
        self.table.on_pay = self._pay_debt

    def _on_search(self, event=None):
        query = self.search_entry.get().strip()
        if query:
            data = CustomerService.search(query)
        else:
            data = CustomerService.get_all()
        self._populate_table(data)

    def _add_customer(self):
        CustomerFormDialog(self, on_save=self.refresh)

    def _edit_customer(self, row_data):
        CustomerFormDialog(self, customer=row_data, on_save=self.refresh)

    def _delete_customer(self, row_data):
        if show_confirm(self, t("common.delete"), f"Are you sure you want to delete {row_data['name']}?"):
            if CustomerService.delete(row_data['id']):
                self.refresh()
            else:
                show_message(self, t("common.error"), "Cannot delete customer", "error")

    def _pay_debt(self, row_data):
        """Handle debt payment for a customer."""
        balance = row_data.get('balance', 0)
        if balance <= 0:
            show_message(self, "Info", f"{row_data['name']} has no outstanding debt.", "info")
            return

        dialog = ctk.CTkInputDialog(
            text=f"Current debt: {format_currency(balance, CURRENCY_SYMBOL)}\n\nEnter amount to settle:",
            title=f"💰 Payment from {row_data['name']}"
        )
        amount_str = dialog.get_input()
        if not amount_str:
            return

        try:
            amount = float(amount_str)
            if amount <= 0:
                show_message(self, t("common.error"), "Amount must be positive.", "error")
                return
            if amount > balance:
                show_message(self, t("common.error"), f"Amount exceeds debt ({format_currency(balance, CURRENCY_SYMBOL)}).", "error")
                return
        except ValueError:
            show_message(self, t("common.error"), "Invalid amount.", "error")
            return

        user = AuthService.get_current_user()
        user_id = user['id'] if user else 1

        success = CustomerService.add_payment(row_data['id'], amount, user_id)
        if success:
            show_message(self, t("common.success"), f"Payment of {format_currency(amount, CURRENCY_SYMBOL)} recorded successfully!", "success")
            self.refresh()
        else:
            show_message(self, t("common.error"), "Failed to record payment.", "error")

    def _populate_table(self, data):
        for d in data:
            d['balance_fmt'] = format_currency(d['balance'], CURRENCY_SYMBOL)
            d['created_at'] = d['created_at'][:10] if d['created_at'] else ""
        self.table.set_data(data)

    def refresh(self):
        data = CustomerService.get_all()
        self._populate_table(data)
        
        debt = CustomerService.get_total_debt()
        self.total_debt_lbl.configure(text=format_currency(debt, CURRENCY_SYMBOL))

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

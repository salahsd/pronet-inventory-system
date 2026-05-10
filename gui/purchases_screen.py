# -*- coding: utf-8 -*-
"""
PRONET - Purchases Management Screen
شاشة إدارة المشتريات وفواتير الموردين
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.product_service import ProductService
from services.auth_service import AuthService
from services.supplier_service import SupplierService
from services.purchase_service import PurchaseService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message
from utils.validators import format_currency


class PurchaseFormDialog(ctk.CTkToplevel):
    """Dialog for creating a new purchase invoice."""

    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.result = None
        self.cart_items = {}  # {product_id: {'product': dict, 'qty': int, 'price': float}}

        self.title(t("purchases.add"))
        self.geometry("800x600")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 800) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 600) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        self._create_widgets()
        self.products_data = ProductService.get_all()

    def _create_widgets(self):
        # ── Top Bar (Search) ──
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=15, pady=15)

        self.search_entry = ctk.CTkEntry(
            top_frame, height=38, font=ctk.CTkFont(size=13),
            placeholder_text=t("products.search") + " (Barcode / Name)",
            fg_color=COLORS["bg_card"], border_color=COLORS["border"],
            corner_radius=8
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<Return>", self._on_search)

        ctk.CTkButton(
            top_frame, text="🔍", width=40, height=38,
            fg_color=COLORS["info"], command=self._on_search
        ).pack(side="left")

        # ── Main Content (Split) ──
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # Left: Search Results
        self.results_frame = ctk.CTkScrollableFrame(
            content_frame, fg_color=COLORS["bg_card"], corner_radius=8,
            border_width=1, border_color=COLORS["border"],
            scrollbar_button_color=COLORS["border"]
        )
        self.results_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Right: Cart
        cart_outer = ctk.CTkFrame(
            content_frame, fg_color=COLORS["bg_card"], corner_radius=8,
            border_width=1, border_color=COLORS["border"]
        )
        cart_outer.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        cart_outer.pack_propagate(False)

        ctk.CTkLabel(cart_outer, text="🛒 Purchase Cart", font=ctk.CTkFont(weight="bold")).pack(pady=10)

        self.cart_scroll = ctk.CTkScrollableFrame(
            cart_outer, fg_color="transparent",
            scrollbar_button_color=COLORS["border"]
        )
        self.cart_scroll.pack(fill="both", expand=True, padx=5, pady=5)

        # ── Bottom Bar (Totals & Save) ──
        bottom_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=8, height=60)
        bottom_frame.pack(fill="x", padx=15, pady=(0, 15))
        bottom_frame.pack_propagate(False)

        self.total_label = ctk.CTkLabel(
            bottom_frame, text="Total: 0.00 " + CURRENCY_SYMBOL,
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["success"]
        )
        self.total_label.pack(side="left", padx=20)
        
        # Supplier Selection
        self.suppliers_data = SupplierService.get_all()
        supplier_names = ["Walk-in Supplier"] + [s['name'] for s in self.suppliers_data]
        self.supplier_var = ctk.StringVar(value="Walk-in Supplier")
        
        self.supplier_menu = ctk.CTkOptionMenu(
            bottom_frame, variable=self.supplier_var, values=supplier_names,
            width=140, height=28, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"]
        )
        self.supplier_menu.pack(side="left", padx=10)

        # Amount Paid
        ctk.CTkLabel(bottom_frame, text="Paid:", font=ctk.CTkFont(size=12)).pack(side="left", padx=(10, 2))
        self.paid_entry = ctk.CTkEntry(bottom_frame, width=80, height=28, font=ctk.CTkFont(size=12))
        self.paid_entry.pack(side="left")
        self.paid_entry.insert(0, "")

        btn_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        btn_frame.pack(side="right", padx=15)

        ctk.CTkButton(
            btn_frame, text=t("common.cancel"),
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], command=self.destroy
        ).pack(side="left", padx=5)

        self.save_btn = ctk.CTkButton(
            btn_frame, text="💾 Save Purchase",
            fg_color=COLORS["primary"], font=ctk.CTkFont(weight="bold"),
            state="disabled", command=self._save
        )
        self.save_btn.pack(side="left", padx=5)

    def _on_search(self, event=None):
        query = self.search_entry.get().strip().lower()
        if not query:
            return

        # Clear results
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        results = [p for p in self.products_data 
                   if query in p['name'].lower() or query == p.get('barcode', '')]

        if not results:
            ctk.CTkLabel(self.results_frame, text=t("common.no_data")).pack(pady=20)
            return

        for p in results:
            row = ctk.CTkFrame(self.results_frame, fg_color="transparent")
            row.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(row, text=p['name'], font=ctk.CTkFont(weight="bold"), width=150, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=f"Stock: {p['quantity']}", font=ctk.CTkFont(size=11), text_color=COLORS["text_secondary"]).pack(side="left", padx=5)
            
            ctk.CTkButton(
                row, text="➕ Add", width=50, height=24, fg_color=COLORS["success"],
                command=lambda prod=p: self._add_to_cart(prod)
            ).pack(side="right")

    def _add_to_cart(self, product):
        pid = product['id']
        if pid not in self.cart_items:
            self.cart_items[pid] = {
                'product': product,
                'qty': 1,
                'price': product['purchase_price']
            }
        else:
            self.cart_items[pid]['qty'] += 1
        
        self._render_cart()
        self.search_entry.delete(0, "end")

    def _render_cart(self):
        for widget in self.cart_scroll.winfo_children():
            widget.destroy()

        total = 0
        for pid, item in self.cart_items.items():
            prod = item['product']
            qty = item['qty']
            price = item['price']
            total += qty * price

            row = ctk.CTkFrame(self.cart_scroll, fg_color=COLORS["bg_dark"], corner_radius=6)
            row.pack(fill="x", pady=2, padx=2)
            
            # Name
            ctk.CTkLabel(row, text=prod['name'], font=ctk.CTkFont(size=12, weight="bold"), width=120, anchor="w").pack(side="left", padx=5, pady=5)
            
            # Qty entry
            q_entry = ctk.CTkEntry(row, width=40, height=24, font=ctk.CTkFont(size=11))
            q_entry.pack(side="left", padx=2)
            q_entry.insert(0, str(qty))
            q_entry.bind("<FocusOut>", lambda e, id=pid, ent=q_entry: self._update_item_qty(id, ent.get()))

            # Price entry
            p_entry = ctk.CTkEntry(row, width=60, height=24, font=ctk.CTkFont(size=11))
            p_entry.pack(side="left", padx=5)
            p_entry.insert(0, str(price))
            p_entry.bind("<FocusOut>", lambda e, id=pid, ent=p_entry: self._update_item_price(id, ent.get()))

            # Remove
            ctk.CTkButton(
                row, text="✖", width=24, height=24, fg_color=COLORS["danger"],
                command=lambda id=pid: self._remove_from_cart(id)
            ).pack(side="right", padx=5)

        self.total_label.configure(text=f"Total: {format_currency(total, CURRENCY_SYMBOL)}")
        self.save_btn.configure(state="normal" if self.cart_items else "disabled")

    def _update_item_qty(self, pid, val):
        try:
            qty = int(val)
            if qty > 0:
                self.cart_items[pid]['qty'] = qty
        except ValueError:
            pass
        self._render_cart()

    def _update_item_price(self, pid, val):
        try:
            price = float(val)
            if price >= 0:
                self.cart_items[pid]['price'] = price
        except ValueError:
            pass
        self._render_cart()

    def _remove_from_cart(self, pid):
        if pid in self.cart_items:
            del self.cart_items[pid]
            self._render_cart()

    def _save(self):
        user = AuthService.get_current_user()
        if not user:
            return

        # Find supplier ID
        supplier_id = None
        selected_supp_name = self.supplier_var.get()
        if selected_supp_name != "Walk-in Supplier":
            for s in self.suppliers_data:
                if s['name'] == selected_supp_name:
                    supplier_id = s['id']
                    break
                    
        # Calculate Total
        total_amount = sum(item['qty'] * item['price'] for item in self.cart_items.values())
        
        # Parse Amount Paid
        paid_str = self.paid_entry.get().strip()
        if paid_str:
            try:
                amount_paid = float(paid_str)
            except ValueError:
                show_message(self, t("common.error"), "Invalid paid amount", "error")
                return
        else:
            amount_paid = total_amount
            
        # Validate Debt
        if amount_paid < total_amount and supplier_id is None:
            show_message(self, t("common.error"), "Walk-in suppliers cannot have unpaid debt. Please select a supplier or pay in full.", "error")
            return

        items = []
        for item in self.cart_items.values():
            items.append({
                'product_id': item['product']['id'],
                'quantity': item['qty'],
                'unit_price': item['price']
            })

        invoice_id = PurchaseService.create_purchase(
            user_id=user['id'],
            items=items,
            supplier_id=supplier_id,
            amount_paid=amount_paid
        )

        if invoice_id:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            show_message(self, t("common.error"), "Failed to save purchase", "error")


class PurchasesScreen(ctk.CTkFrame):
    """Purchases history screen."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"🛍️  {t('purchases.title')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        ctk.CTkButton(
            header, text=f"➕  {t('purchases.add')}",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=COLORS["success"], hover_color="#388E3C",
            height=38, corner_radius=10, width=160,
            command=self._add_purchase
        ).pack(side="right")

        # ── Stats ──
        stats_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10, height=60)
        stats_frame.pack(fill="x", padx=15, pady=(0, 15))
        stats_frame.pack_propagate(False)

        ctk.CTkLabel(stats_frame, text="📅 Monthly Purchases Total:", font=ctk.CTkFont(size=14)).pack(side="left", padx=20)
        self.total_lbl = ctk.CTkLabel(stats_frame, text="0.00", font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["danger"])
        self.total_lbl.pack(side="left", padx=10)

        # ── Table ──
        columns = [
            {'key': 'invoice_number', 'title': "Invoice", 'width': 150, 'anchor': 'w'},
            {'key': 'supplier_name', 'title': "Supplier", 'width': 200, 'anchor': 'w', 'expand': True},
            {'key': 'net_amount_fmt', 'title': "Amount", 'width': 120, 'anchor': 'center'},
            {'key': 'created_at', 'title': "Date", 'width': 150, 'anchor': 'center'},
            {'key': 'username', 'title': "User", 'width': 100, 'anchor': 'center'},
        ]

        self.table = DataTable(self, columns=columns, show_actions=False)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def _add_purchase(self):
        PurchaseFormDialog(self, on_save=self.refresh)

    def refresh(self):
        data = PurchaseService.get_recent_purchases()
        for d in data:
            d['net_amount_fmt'] = format_currency(d['net_amount'], CURRENCY_SYMBOL)
            d['created_at'] = d['created_at'][:16] if d['created_at'] else ""
        
        self.table.set_data(data)
        
        total = PurchaseService.get_monthly_purchases_total()
        self.total_lbl.configure(text=format_currency(total, CURRENCY_SYMBOL))

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

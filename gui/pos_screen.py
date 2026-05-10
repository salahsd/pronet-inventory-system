# -*- coding: utf-8 -*-
"""
PRONET - Point of Sale (POS) Screen
شاشة نقطة البيع
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.product_service import ProductService, CategoryService
from services.sales_service import SalesService
from services.customer_service import CustomerService
from services.auth_service import AuthService
from gui.components.dialogs import show_message, show_confirm
from utils.validators import format_currency


class POSScreen(ctk.CTkFrame):
    """
    Point of Sale screen for processing sales.
    Contains:
    - Product grid/list with category filter
    - Barcode scanner input
    - Shopping cart (invoice items)
    - Total calculation & checkout
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.cart_items = {}  # {product_id: {'product': dict, 'qty': int}}
        self.products_data = []
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        """Build the POS layout (Left: Products, Right: Cart)."""
        # Configure layout
        self.grid_columnconfigure(0, weight=6)  # Left side (products)
        self.grid_columnconfigure(1, weight=4)  # Right side (cart)
        self.grid_rowconfigure(0, weight=1)

        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        """Build the products selection area."""
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(15, 7), pady=15)

        # ── Search & Barcode Bar ──
        search_bar = ctk.CTkFrame(left_frame, fg_color=COLORS["bg_card"], corner_radius=10, height=55)
        search_bar.pack(fill="x", pady=(0, 10))
        search_bar.pack_propagate(False)

        # Barcode Icon
        ctk.CTkLabel(search_bar, text="🛒", font=ctk.CTkFont(size=20)).pack(side="left", padx=(15, 5))

        # Barcode / Search Entry
        self.search_entry = ctk.CTkEntry(
            search_bar,
            placeholder_text=t("products.barcode") + " / " + t("products.name") + "...",
            font=ctk.CTkFont(size=14),
            height=38,
            fg_color="#0D1B2A",
            border_color=COLORS["border"],
            corner_radius=8
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=5, pady=8)
        self.search_entry.bind("<Return>", self._on_barcode_scan)
        self.search_entry.bind("<KeyRelease>", self._on_search_typing)

        # Category Filter
        categories = CategoryService.get_all()
        cat_names = [t("common.filter") + ": " + t("categories.title")] + [c['name'] for c in categories]
        self._categories_list = categories

        self.cat_filter = ctk.CTkOptionMenu(
            search_bar, values=cat_names,
            height=38, width=180,
            font=ctk.CTkFont(size=12),
            fg_color=COLORS["bg_dark"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            dropdown_fg_color=COLORS["bg_card"],
            corner_radius=8,
            command=self._on_category_filter
        )
        self.cat_filter.pack(side="right", padx=(5, 15), pady=8)

        # ── Products Grid (Scrollable) ──
        self.products_scroll = ctk.CTkScrollableFrame(
            left_frame,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["primary"],
        )
        self.products_scroll.pack(fill="both", expand=True)

        # Configure columns for grid layout
        for i in range(4):
            self.products_scroll.grid_columnconfigure(i, weight=1, uniform="prod")

    def _build_right_panel(self):
        """Build the shopping cart and checkout area."""
        right_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12,
                                   border_width=1, border_color=COLORS["border"])
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(7, 15), pady=15)
        right_frame.pack_propagate(False)

        # ── Cart Header ──
        header = ctk.CTkFrame(right_frame, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(
            header, text=f"🧾  {t('sidebar.pos')}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_primary"]
        ).pack(side="left")

        ctk.CTkButton(
            header, text=t("common.delete"),
            font=ctk.CTkFont(size=12), width=70, height=28,
            fg_color="transparent", hover_color="#333",
            border_width=1, border_color=COLORS["danger"],
            text_color=COLORS["danger"], corner_radius=6,
            command=self._clear_cart
        ).pack(side="right")

        # Table Headers
        theader = ctk.CTkFrame(right_frame, fg_color=COLORS["bg_dark"], height=30, corner_radius=6)
        theader.pack(fill="x", padx=10, pady=(0, 5))
        theader.pack_propagate(False)
        
        ctk.CTkLabel(theader, text=t("products.name"), width=120, anchor="w", font=ctk.CTkFont(size=11, weight="bold")).pack(side="left", padx=5)
        ctk.CTkLabel(theader, text="Total", width=60, anchor="e", font=ctk.CTkFont(size=11, weight="bold")).pack(side="right", padx=10)
        ctk.CTkLabel(theader, text="Price", width=60, anchor="center", font=ctk.CTkFont(size=11, weight="bold")).pack(side="right", padx=5)
        ctk.CTkLabel(theader, text="Qty", width=60, anchor="center", font=ctk.CTkFont(size=11, weight="bold")).pack(side="right", padx=5)

        # ── Cart Items (Scrollable) ──
        self.cart_scroll = ctk.CTkScrollableFrame(
            right_frame, fg_color="transparent",
            scrollbar_button_color=COLORS["border"]
        )
        self.cart_scroll.pack(fill="both", expand=True, padx=5, pady=5)

        # ── Totals & Checkout ──
        checkout_frame = ctk.CTkFrame(right_frame, fg_color=COLORS["bg_dark"], corner_radius=0)
        checkout_frame.pack(fill="x", side="bottom")

        # Total Amount
        total_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        total_row.pack(fill="x", padx=20, pady=(15, 5))

        ctk.CTkLabel(total_row, text=t("dashboard.today_sales") + " (Total):", 
                     font=ctk.CTkFont(size=14), text_color=COLORS["text_secondary"]).pack(side="left")
        
        self.total_label = ctk.CTkLabel(total_row, text="0.00 " + CURRENCY_SYMBOL, 
                                        font=ctk.CTkFont(size=22, weight="bold"), text_color=COLORS["success"])
        self.total_label.pack(side="right")

        # Discount row
        discount_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        discount_row.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(discount_row, text="Discount:", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(side="left")
        self.discount_entry = ctk.CTkEntry(discount_row, width=80, height=28, placeholder_text="0", font=ctk.CTkFont(size=12))
        self.discount_entry.pack(side="right")
        self.discount_entry.insert(0, "0")
        self.discount_entry.bind("<KeyRelease>", lambda e: self._update_totals())

        # Customer Selection
        customer_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        customer_row.pack(fill="x", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(customer_row, text="Customer:", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(side="left")
        
        self.customers_data = CustomerService.get_all()
        customer_names = ["Walk-in Customer"] + [c['name'] for c in self.customers_data]
        self.customer_var = ctk.StringVar(value="Walk-in Customer")
        
        self.customer_menu = ctk.CTkOptionMenu(
            customer_row, variable=self.customer_var, values=customer_names,
            width=160, height=28, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"]
        )
        self.customer_menu.pack(side="right")

        # Amount Paid
        paid_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        paid_row.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(paid_row, text="Amount Paid:", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(side="left")
        self.paid_entry = ctk.CTkEntry(paid_row, width=160, height=28, font=ctk.CTkFont(size=12, weight="bold"))
        self.paid_entry.pack(side="right")
        self.paid_entry.insert(0, "") # Empty means pay in full

        # Checkout Button
        self.checkout_btn = ctk.CTkButton(
            checkout_frame, text=f"💳  Checkout",
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=50, corner_radius=8,
            command=self._process_checkout
        )
        self.checkout_btn.pack(fill="x", padx=20, pady=(0, 20))

    def _render_product_grid(self, data):
        """Render product cards in the grid."""
        # Clear current grid
        for widget in self.products_scroll.winfo_children():
            widget.destroy()

        if not data:
            ctk.CTkLabel(
                self.products_scroll, 
                text=f"📭  {t('common.no_data')}",
                font=ctk.CTkFont(size=14), text_color=COLORS["text_secondary"]
            ).grid(row=0, column=0, columnspan=4, pady=40)
            return

        row = 0
        col = 0
        for product in data:
            # Skip out of stock
            if product.get('quantity', 0) <= 0:
                continue

            card = ctk.CTkFrame(
                self.products_scroll, fg_color=COLORS["bg_card"],
                corner_radius=10, border_width=1, border_color=COLORS["border"],
                width=160, height=120
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            # Bind click event
            card.bind("<Button-1>", lambda e, p=product: self._add_to_cart(p))
            card.bind("<Enter>", lambda e, c=card: c.configure(border_color=COLORS["primary"]))
            card.bind("<Leave>", lambda e, c=card: c.configure(border_color=COLORS["border"]))

            # Name
            name_lbl = ctk.CTkLabel(
                card, text=product['name'], font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_primary"], wraplength=140
            )
            name_lbl.pack(pady=(15, 5), padx=10)
            name_lbl.bind("<Button-1>", lambda e, p=product: self._add_to_cart(p))

            # Stock qty
            qty_lbl = ctk.CTkLabel(
                card, text=f"{product['quantity']} in stock", font=ctk.CTkFont(size=10),
                text_color=COLORS["text_secondary"]
            )
            qty_lbl.pack(pady=0)
            qty_lbl.bind("<Button-1>", lambda e, p=product: self._add_to_cart(p))

            # Price
            price_lbl = ctk.CTkLabel(
                card, text=format_currency(product['selling_price'], CURRENCY_SYMBOL),
                font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["success"]
            )
            price_lbl.pack(side="bottom", pady=10)
            price_lbl.bind("<Button-1>", lambda e, p=product: self._add_to_cart(p))

            col += 1
            if col > 3:
                col = 0
                row += 1

    def _render_cart(self):
        """Render items in the cart panel."""
        for widget in self.cart_scroll.winfo_children():
            widget.destroy()

        for pid, item in self.cart_items.items():
            prod = item['product']
            qty = item['qty']
            price = prod['selling_price']
            total = qty * price

            row = ctk.CTkFrame(self.cart_scroll, fg_color="transparent", height=40)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            # Delete btn
            del_btn = ctk.CTkButton(
                row, text="✖", width=25, height=25, fg_color="transparent",
                hover_color=COLORS["danger"], text_color=COLORS["text_secondary"],
                command=lambda id=pid: self._remove_from_cart(id)
            )
            del_btn.pack(side="left", padx=(0, 5))

            # Name
            ctk.CTkLabel(row, text=prod['name'], font=ctk.CTkFont(size=11), anchor="w",
                         text_color=COLORS["text_primary"]).pack(side="left", expand=True, fill="x")

            # Total
            ctk.CTkLabel(row, text=format_currency(total, ""), font=ctk.CTkFont(size=11, weight="bold"), 
                         anchor="e", width=60).pack(side="right", padx=(5, 10))

            # Price
            ctk.CTkLabel(row, text=f"{price:g}", font=ctk.CTkFont(size=11), 
                         anchor="center", text_color=COLORS["text_secondary"], width=60).pack(side="right", padx=5)

            # Qty Controls
            qty_frame = ctk.CTkFrame(row, fg_color="transparent", width=70)
            qty_frame.pack(side="right", padx=5)
            
            ctk.CTkButton(qty_frame, text="-", width=20, height=20, fg_color=COLORS["bg_dark"],
                          command=lambda id=pid: self._change_qty(id, -1)).pack(side="left")
            ctk.CTkLabel(qty_frame, text=str(qty), width=20, font=ctk.CTkFont(size=11, weight="bold")).pack(side="left")
            ctk.CTkButton(qty_frame, text="+", width=20, height=20, fg_color=COLORS["bg_dark"],
                          command=lambda id=pid: self._change_qty(id, 1)).pack(side="left")

        self._update_totals()

    def _add_to_cart(self, product):
        """Add product to cart or increase quantity."""
        pid = product['id']
        
        if pid in self.cart_items:
            # Check stock limit
            if self.cart_items[pid]['qty'] < product['quantity']:
                self.cart_items[pid]['qty'] += 1
            else:
                # Flash error or just ignore
                pass
        else:
            if product['quantity'] > 0:
                self.cart_items[pid] = {'product': product, 'qty': 1}

        self._render_cart()
        
        # Clear search and refocus
        self.search_entry.delete(0, "end")
        self.search_entry.focus()

    def _remove_from_cart(self, product_id):
        if product_id in self.cart_items:
            del self.cart_items[product_id]
            self._render_cart()

    def _change_qty(self, product_id, delta):
        if product_id in self.cart_items:
            item = self.cart_items[product_id]
            new_qty = item['qty'] + delta
            
            if new_qty <= 0:
                self._remove_from_cart(product_id)
            elif new_qty <= item['product']['quantity']:
                item['qty'] = new_qty
                self._render_cart()

    def _clear_cart(self):
        self.cart_items.clear()
        self.discount_entry.delete(0, "end")
        self.discount_entry.insert(0, "0")
        self.paid_entry.delete(0, "end")
        self.customer_var.set("Walk-in Customer")
        self._render_cart()

    def _update_totals(self):
        """Calculate and display totals."""
        total = sum(item['qty'] * item['product']['selling_price'] for item in self.cart_items.values())
        
        try:
            discount = float(self.discount_entry.get() or 0)
        except ValueError:
            discount = 0
            
        net = max(0, total - discount)
        self.total_label.configure(text=format_currency(net, CURRENCY_SYMBOL))

        # Update button state
        if len(self.cart_items) > 0:
            self.checkout_btn.configure(state="normal", fg_color=COLORS["primary"])
        else:
            self.checkout_btn.configure(state="disabled", fg_color=COLORS["bg_dark"])

    def _on_barcode_scan(self, event=None):
        """Handle Enter key in search box (Barcode scanner logic)."""
        query = self.search_entry.get().strip()
        if not query:
            return

        # Find exact barcode match
        product = ProductService.get_by_barcode(query)
        if product:
            self._add_to_cart(product)
        else:
            # Maybe it was just a manual search, trigger grid filter
            self._on_search_typing()

    def _on_search_typing(self, event=None):
        """Filter product grid as user types (if not Enter key)."""
        # Skip if Enter key (handled by _on_barcode_scan)
        if event and event.keysym == 'Return':
            return
            
        query = self.search_entry.get().strip()
        self._filter_products(query)

    def _on_category_filter(self, value):
        self._filter_products()

    def _filter_products(self, query=""):
        """Filter the loaded products list."""
        filtered = self.products_data
        
        # Apply Category
        cat_filter = self.cat_filter.get()
        if not cat_filter.startswith(t("common.filter")):
            for c in self._categories_list:
                if c['name'] == cat_filter:
                    filtered = [p for p in filtered if p.get('category_id') == c['id']]
                    break

        # Apply Search
        if query:
            q = query.lower()
            filtered = [p for p in filtered if q in p['name'].lower() or q == p.get('barcode', '')]

        self._render_product_grid(filtered)

    def _process_checkout(self):
        """Complete the sale."""
        if not self.cart_items:
            return

        user = AuthService.get_current_user()
        if not user:
            show_message(self, t("common.error"), "No active user", "error")
            return

        try:
            discount = float(self.discount_entry.get() or 0)
        except ValueError:
            discount = 0

        # Find customer ID
        customer_id = None
        selected_cust_name = self.customer_var.get()
        if selected_cust_name != "Walk-in Customer":
            for c in self.customers_data:
                if c['name'] == selected_cust_name:
                    customer_id = c['id']
                    break

        # Calculate Net Amount
        total = sum(item['qty'] * item['product']['selling_price'] for item in self.cart_items.values())
        net_amount = max(0, total - discount)

        # Parse Amount Paid
        paid_str = self.paid_entry.get().strip()
        if paid_str:
            try:
                amount_paid = float(paid_str)
            except ValueError:
                show_message(self, t("common.error"), "Invalid paid amount", "error")
                return
        else:
            amount_paid = net_amount

        # Validate Walk-in customer debt
        if amount_paid < net_amount and customer_id is None:
            show_message(self, t("common.error"), "Walk-in customers cannot have unpaid debt. Please select a customer or pay in full.", "error")
            return

        # Build items list
        items = []
        for item in self.cart_items.values():
            items.append({
                'product_id': item['product']['id'],
                'quantity': item['qty'],
                'unit_price': item['product']['selling_price']
            })

        # Create sale
        invoice_id = SalesService.create_sale(
            user_id=user['id'],
            items=items,
            customer_id=customer_id,
            discount=discount,
            payment_method="cash",
            amount_paid=amount_paid
        )

        if invoice_id:
            show_message(self, t("common.success"), "Sale completed successfully!", "success")
            self._clear_cart()
            self.refresh()  # Refresh product stock
        else:
            show_message(self, t("common.error"), "Failed to process sale.", "error")

    def refresh(self):
        """Reload products data from DB."""
        self.products_data = ProductService.get_all()
        self._filter_products()
        self.search_entry.focus()

    def update_language(self):
        """Rebuild on language change."""
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

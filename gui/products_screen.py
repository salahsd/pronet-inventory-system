# -*- coding: utf-8 -*-
"""
PRONET - Products Management Screen
شاشة إدارة المنتجات
"""

import customtkinter as ctk
from tkinter import filedialog
import os
import shutil

from config import COLORS, CURRENCY_SYMBOL, IMAGES_DIR
from locales.i18n import t
from services.product_service import ProductService, CategoryService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message, show_confirm
from utils.validators import format_currency, validate_price, validate_required


class ProductFormDialog(ctk.CTkToplevel):
    """Dialog for adding/editing a product."""

    def __init__(self, master, product=None, on_save=None):
        super().__init__(master)
        self.product = product
        self.on_save = on_save
        self.result = None
        self.selected_image_path = ""

        is_edit = product is not None
        title = t("products.edit") if is_edit else t("products.add")

        self.title(title)
        self.geometry("550x620")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center on parent
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 550) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 620) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        # ── Scrollable Card ──
        card = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg_card"], corner_radius=14,
            border_width=1, border_color=COLORS["border"],
            scrollbar_button_color=COLORS["border"],
        )
        card.pack(fill="both", expand=True, padx=12, pady=12)

        # Title
        ctk.CTkLabel(card, text=f"📦  {title}",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color=COLORS["text_primary"]
                     ).pack(pady=(15, 12))

        # ── Product Name ──
        self.name_entry = self._create_field(card, t("products.name"), "products.name")

        # ── Barcode ──
        barcode_frame = ctk.CTkFrame(card, fg_color="transparent")
        barcode_frame.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(barcode_frame, text=t("products.barcode"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        barcode_row = ctk.CTkFrame(barcode_frame, fg_color="transparent")
        barcode_row.pack(fill="x", pady=(4, 0))

        self.barcode_entry = ctk.CTkEntry(
            barcode_row, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text=t("products.barcode")
        )
        self.barcode_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ctk.CTkButton(
            barcode_row, text="🔄", width=40, height=38,
            fg_color=COLORS["info"], hover_color=COLORS["primary"],
            corner_radius=8, command=self._generate_barcode
        ).pack(side="right")

        # ── Category Dropdown ──
        cat_frame = ctk.CTkFrame(card, fg_color="transparent")
        cat_frame.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(cat_frame, text=t("products.category"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.categories = CategoryService.get_all()
        cat_names = [c['name'] for c in self.categories]
        cat_names.insert(0, "-- " + t("products.category") + " --")

        self.category_menu = ctk.CTkOptionMenu(
            cat_frame, values=cat_names, height=38,
            font=ctk.CTkFont(size=12),
            fg_color="#0D1B2A", button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            dropdown_fg_color=COLORS["bg_card"], corner_radius=8
        )
        self.category_menu.pack(fill="x", pady=(4, 0))
        self.category_menu.set(cat_names[0])

        # ── Price Fields (side by side) ──
        prices_frame = ctk.CTkFrame(card, fg_color="transparent")
        prices_frame.pack(fill="x", padx=20, pady=(0, 8))
        prices_frame.grid_columnconfigure(0, weight=1)
        prices_frame.grid_columnconfigure(1, weight=1)

        # Purchase price
        pp_frame = ctk.CTkFrame(prices_frame, fg_color="transparent")
        pp_frame.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        ctk.CTkLabel(pp_frame, text=f"{t('products.purchase_price')} ({CURRENCY_SYMBOL})",
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.purchase_price_entry = ctk.CTkEntry(
            pp_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text="0.00"
        )
        self.purchase_price_entry.pack(fill="x", pady=(4, 0))

        # Selling price
        sp_frame = ctk.CTkFrame(prices_frame, fg_color="transparent")
        sp_frame.grid(row=0, column=1, padx=(5, 0), sticky="ew")

        ctk.CTkLabel(sp_frame, text=f"{t('products.selling_price')} ({CURRENCY_SYMBOL})",
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.selling_price_entry = ctk.CTkEntry(
            sp_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text="0.00"
        )
        self.selling_price_entry.pack(fill="x", pady=(4, 0))

        # ── Quantity Fields (side by side) ──
        qty_frame = ctk.CTkFrame(card, fg_color="transparent")
        qty_frame.pack(fill="x", padx=20, pady=(0, 8))
        qty_frame.grid_columnconfigure(0, weight=1)
        qty_frame.grid_columnconfigure(1, weight=1)

        # Quantity
        q_frame = ctk.CTkFrame(qty_frame, fg_color="transparent")
        q_frame.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        ctk.CTkLabel(q_frame, text=t("products.quantity"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.quantity_entry = ctk.CTkEntry(
            q_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text="0"
        )
        self.quantity_entry.pack(fill="x", pady=(4, 0))

        # Min quantity
        mq_frame = ctk.CTkFrame(qty_frame, fg_color="transparent")
        mq_frame.grid(row=0, column=1, padx=(5, 0), sticky="ew")

        ctk.CTkLabel(mq_frame, text=t("products.min_quantity"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.min_qty_entry = ctk.CTkEntry(
            mq_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text="5"
        )
        self.min_qty_entry.pack(fill="x", pady=(4, 0))

        # ── Image ──
        img_frame = ctk.CTkFrame(card, fg_color="transparent")
        img_frame.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(img_frame, text=t("products.image"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        img_row = ctk.CTkFrame(img_frame, fg_color="transparent")
        img_row.pack(fill="x", pady=(4, 0))

        self.image_label = ctk.CTkLabel(
            img_row, text="No image selected",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"], anchor="w"
        )
        self.image_label.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            img_row, text="📁  Browse", width=100, height=34,
            fg_color=COLORS["info"], hover_color=COLORS["primary"],
            corner_radius=8, font=ctk.CTkFont(size=11),
            command=self._browse_image
        ).pack(side="right")

        # ── Pre-fill for edit mode ──
        if is_edit:
            self.name_entry.insert(0, product.get('name', ''))
            self.barcode_entry.insert(0, product.get('barcode', ''))
            self.purchase_price_entry.insert(0, str(product.get('purchase_price', 0)))
            self.selling_price_entry.insert(0, str(product.get('selling_price', 0)))
            self.quantity_entry.insert(0, str(product.get('quantity', 0)))
            self.min_qty_entry.insert(0, str(product.get('min_quantity', 5)))

            # Set category dropdown
            if product.get('category_id'):
                for c in self.categories:
                    if c['id'] == product['category_id']:
                        self.category_menu.set(c['name'])
                        break

            if product.get('image_path'):
                self.selected_image_path = product['image_path']
                self.image_label.configure(text=os.path.basename(product['image_path']))

        # ── Buttons ──
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(10, 15))

        ctk.CTkButton(
            btn_frame, text=f"✖  {t('common.cancel')}",
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], height=40, corner_radius=8,
            command=self._cancel
        ).pack(side="left", expand=True, padx=(0, 5), fill="x")

        ctk.CTkButton(
            btn_frame, text=f"💾  {t('common.save')}",
            fg_color=COLORS["success"], hover_color="#388E3C",
            height=40, corner_radius=8, font=ctk.CTkFont(weight="bold"),
            command=self._save
        ).pack(side="right", expand=True, padx=(5, 0), fill="x")

        self.name_entry.focus()
        self.bind("<Escape>", lambda e: self._cancel())

    def _create_field(self, parent, label, placeholder_key=""):
        """Helper to create a labeled text entry."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(frame, text=label,
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        entry = ctk.CTkEntry(
            frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text=label
        )
        entry.pack(fill="x", pady=(4, 0))
        return entry

    def _generate_barcode(self):
        """Generate a random barcode."""
        barcode = ProductService.generate_barcode()
        self.barcode_entry.delete(0, "end")
        self.barcode_entry.insert(0, barcode)

    def _browse_image(self):
        """Open file dialog to select an image."""
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.webp")]
        )
        if file_path:
            self.selected_image_path = file_path
            self.image_label.configure(text=os.path.basename(file_path))

    def _save(self):
        """Save product data."""
        name = self.name_entry.get().strip()
        valid, msg = validate_required(name, t("products.name"))
        if not valid:
            show_message(self, t("common.error"), msg, "error")
            return

        barcode = self.barcode_entry.get().strip()

        # Get category ID
        category_id = None
        selected_cat = self.category_menu.get()
        for c in self.categories:
            if c['name'] == selected_cat:
                category_id = c['id']
                break

        # Parse prices
        try:
            purchase_price = float(self.purchase_price_entry.get() or 0)
        except ValueError:
            show_message(self, t("common.error"), "Invalid purchase price", "error")
            return

        try:
            selling_price = float(self.selling_price_entry.get() or 0)
        except ValueError:
            show_message(self, t("common.error"), "Invalid selling price", "error")
            return

        try:
            quantity = int(self.quantity_entry.get() or 0)
        except ValueError:
            show_message(self, t("common.error"), "Invalid quantity", "error")
            return

        try:
            min_quantity = int(self.min_qty_entry.get() or 5)
        except ValueError:
            min_quantity = 5

        # Handle image copy
        image_path = ""
        if self.selected_image_path and os.path.exists(self.selected_image_path):
            # Copy image to product_images directory
            os.makedirs(IMAGES_DIR, exist_ok=True)
            ext = os.path.splitext(self.selected_image_path)[1]
            new_name = f"product_{barcode or name.replace(' ', '_')}{ext}"
            dest = os.path.join(IMAGES_DIR, new_name)
            try:
                shutil.copy2(self.selected_image_path, dest)
                image_path = dest
            except Exception:
                image_path = self.selected_image_path

        if self.product:  # Edit mode
            success = ProductService.update(
                self.product['id'],
                name=name, barcode=barcode, category_id=category_id,
                purchase_price=purchase_price, selling_price=selling_price,
                quantity=quantity, min_quantity=min_quantity,
                image_path=image_path if image_path else self.product.get('image_path', '')
            )
            if success:
                self.result = "updated"
            else:
                show_message(self, t("common.error"), "Failed to update product", "error")
                return
        else:  # Add mode
            new_id = ProductService.create(
                name=name, barcode=barcode, category_id=category_id,
                purchase_price=purchase_price, selling_price=selling_price,
                quantity=quantity, min_quantity=min_quantity,
                image_path=image_path
            )
            if new_id:
                self.result = "created"
            else:
                show_message(self, t("common.error"), "Failed to create product", "error")
                return

        if self.on_save:
            self.on_save()
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.grab_release()
        self.destroy()


class ProductsScreen(ctk.CTkFrame):
    """Products management screen with CRUD, search, and category filter."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        """Build the products screen layout."""
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"📦  {t('products.title')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # Add product button
        ctk.CTkButton(
            header, text=f"➕  {t('products.add')}",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=COLORS["success"], hover_color="#388E3C",
            height=38, corner_radius=10, width=160,
            command=self._add_product
        ).pack(side="right")

        # ── Filters Row ──
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=15, pady=(0, 10))

        # Search
        self.search_entry = ctk.CTkEntry(
            filter_frame, height=38, font=ctk.CTkFont(size=13),
            placeholder_text=f"🔍  {t('products.search')}",
            fg_color=COLORS["bg_card"], border_color=COLORS["border"],
            corner_radius=10, width=350
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        # Category filter
        categories = CategoryService.get_all()
        cat_names = [t('common.filter') + ": " + t('categories.title')]
        cat_names += [c['name'] for c in categories]
        self._categories_list = categories

        self.cat_filter = ctk.CTkOptionMenu(
            filter_frame, values=cat_names, height=38,
            font=ctk.CTkFont(size=12), width=200,
            fg_color=COLORS["bg_card"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            dropdown_fg_color=COLORS["bg_card"], corner_radius=10,
            command=self._on_category_filter
        )
        self.cat_filter.set(cat_names[0])
        self.cat_filter.pack(side="left", padx=(0, 10))

        # Product count label
        self.count_label = ctk.CTkLabel(
            filter_frame, text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.count_label.pack(side="right")

        # ── Stats Row ──
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=15, pady=(0, 10))

        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)

        # Mini stat cards
        self.stat_total = self._create_mini_stat(stats_frame, "📦", t("dashboard.total_products"), "0", 0)
        self.stat_low = self._create_mini_stat(stats_frame, "⚠️", t("dashboard.low_stock"), "0", 1)
        self.stat_out = self._create_mini_stat(stats_frame, "🚫", t("inventory.out_of_stock"), "0", 2)
        self.stat_value = self._create_mini_stat(stats_frame, "💰", "Stock Value", "0 " + CURRENCY_SYMBOL, 3)

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': t('common.id'), 'width': 45, 'anchor': 'center'},
            {'key': 'barcode', 'title': t('products.barcode'), 'width': 120, 'anchor': 'center'},
            {'key': 'name', 'title': t('products.name'), 'width': 200, 'anchor': 'w', 'expand': True},
            {'key': 'category_name', 'title': t('products.category'), 'width': 120, 'anchor': 'center'},
            {'key': 'purchase_price', 'title': t('products.purchase_price'), 'width': 100, 'anchor': 'center'},
            {'key': 'selling_price', 'title': t('products.selling_price'), 'width': 100, 'anchor': 'center'},
            {'key': 'quantity', 'title': t('products.quantity'), 'width': 70, 'anchor': 'center'},
            {'key': 'min_quantity', 'title': t('products.min_quantity'), 'width': 70, 'anchor': 'center'},
        ]

        self.table = DataTable(self, columns=columns, show_actions=True)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.table.on_edit = self._edit_product
        self.table.on_delete = self._delete_product

    def _create_mini_stat(self, parent, icon, label, value, col):
        """Create a mini statistics card."""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=10,
                            border_width=1, border_color=COLORS["border"], height=55)
        card.grid(row=0, column=col, padx=4, pady=2, sticky="nsew")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(expand=True, padx=10)

        ctk.CTkLabel(inner, text=f"{icon} {label}",
                     font=ctk.CTkFont(size=10),
                     text_color=COLORS["text_secondary"]
                     ).pack(anchor="w")

        value_label = ctk.CTkLabel(inner, text=value,
                                    font=ctk.CTkFont(size=15, weight="bold"),
                                    text_color=COLORS["text_primary"])
        value_label.pack(anchor="w")

        return value_label

    def _add_product(self):
        """Open dialog to add a new product."""
        ProductFormDialog(self, on_save=self.refresh)

    def _edit_product(self, data):
        """Open dialog to edit a product."""
        # Fetch full product data
        product = ProductService.get_by_id(data['id'])
        if product:
            ProductFormDialog(self, product=product, on_save=self.refresh)

    def _delete_product(self, data):
        """Delete a product after confirmation."""
        confirmed = show_confirm(
            self,
            t("products.delete"),
            t("products.confirm_delete")
        )
        if confirmed:
            success = ProductService.delete(data['id'])
            if success:
                show_message(self, t("common.success"), t("products.deleted_success"), "success")
                self.refresh()

    def _on_search(self):
        """Filter products by search."""
        query = self.search_entry.get().strip()
        if query:
            data = ProductService.search(query)
        else:
            data = ProductService.get_all()
        self._format_and_display(data)

    def _on_category_filter(self, value):
        """Filter products by category."""
        # Check if it's the "All" option
        if value.startswith(t('common.filter')):
            data = ProductService.get_all()
        else:
            # Find category ID
            for c in self._categories_list:
                if c['name'] == value:
                    data = ProductService.get_by_category(c['id'])
                    break
            else:
                data = ProductService.get_all()
        self._format_and_display(data)

    def _format_and_display(self, data):
        """Format prices and display data in table."""
        for item in data:
            item['purchase_price'] = f"{item['purchase_price']:,.2f}"
            item['selling_price'] = f"{item['selling_price']:,.2f}"
        self.table.set_data(data)
        self.count_label.configure(text=f"📊  {len(data)} {t('dashboard.total_products')}")

    def refresh(self):
        """Reload all products data and stats."""
        data = ProductService.get_all()
        self._format_and_display(data)

        # Update stats
        summary = ProductService.get_inventory_summary()
        self.stat_total.configure(text=f"{summary['total_products']:,}")
        self.stat_low.configure(text=f"{summary['low_stock']}")
        self.stat_out.configure(text=f"{summary['out_of_stock']}")
        self.stat_value.configure(text=format_currency(summary['total_value'], CURRENCY_SYMBOL))

    def update_language(self):
        """Rebuild on language change."""
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

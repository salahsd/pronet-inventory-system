# -*- coding: utf-8 -*-
"""
PRONET - Invoices Screen
شاشة إدارة وعرض الفواتير
"""

import customtkinter as ctk

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from database.db_manager import db
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message
from utils.validators import format_currency


class InvoicesScreen(ctk.CTkFrame):
    """
    Screen to list all historical invoices (Sales and Purchases).
    Allows filtering and viewing/printing details.
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"🧾  {t('sidebar.invoices')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # ── Filters ──
        filters_frame = ctk.CTkFrame(self, fg_color="transparent")
        filters_frame.pack(fill="x", padx=15, pady=(0, 10))

        self.search_entry = ctk.CTkEntry(
            filters_frame, height=38, font=ctk.CTkFont(size=13),
            placeholder_text=f"🔍  Search Invoice Number...",
            fg_color=COLORS["bg_card"], border_color=COLORS["border"],
            corner_radius=10, width=250
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        self.type_filter = ctk.CTkOptionMenu(
            filters_frame, values=["All Types", "sale", "purchase"],
            height=38, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"],
            command=self._on_search
        )
        self.type_filter.pack(side="left", padx=10)

        # ── Data Table ──
        columns = [
            {'key': 'invoice_number', 'title': "Invoice #", 'width': 140, 'anchor': 'w'},
            {'key': 'invoice_type_fmt', 'title': "Type", 'width': 100, 'anchor': 'center'},
            {'key': 'party_name', 'title': "Customer / Supplier", 'width': 200, 'anchor': 'w', 'expand': True},
            {'key': 'net_amount_fmt', 'title': "Net Amount", 'width': 120, 'anchor': 'center'},
            {'key': 'paid_amount_fmt', 'title': "Paid", 'width': 100, 'anchor': 'center'},
            {'key': 'remaining_amount_fmt', 'title': "Remaining", 'width': 100, 'anchor': 'center'},
            {'key': 'created_at', 'title': "Date", 'width': 150, 'anchor': 'center'}
        ]

        # Use the table with view action
        self.table = DataTable(self, columns=columns, show_actions=True)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # We repurpose the 'edit' button to be a 'view/print' button
        self.table.on_edit = self._view_invoice
        
        # Hide delete button if we don't want them deleting invoices easily
        self.table.on_delete = lambda d: show_message(self, "Restricted", "Invoice deletion is not permitted for accounting integrity.", "warning")

    def _on_search(self, event=None):
        self.refresh()

    def refresh(self):
        query = self.search_entry.get().strip()
        type_flt = self.type_filter.get()

        sql = """
            SELECT i.*, 
                   COALESCE(c.name, s.name, 'Walk-in') as party_name
            FROM invoices i
            LEFT JOIN customers c ON i.customer_id = c.id
            LEFT JOIN suppliers s ON i.supplier_id = s.id
            WHERE 1=1
        """
        params = []

        if query:
            sql += " AND i.invoice_number LIKE ?"
            params.append(f"%{query}%")
            
        if type_flt != "All Types":
            sql += " AND i.invoice_type = ?"
            params.append(type_flt)

        sql += " ORDER BY i.created_at DESC LIMIT 100"

        data = db.execute_query(sql, tuple(params))
        
        for d in data:
            d['invoice_type_fmt'] = "🟢 Sale" if d['invoice_type'] == 'sale' else "🔴 Purchase"
            d['net_amount_fmt'] = format_currency(d['net_amount'], CURRENCY_SYMBOL)
            d['paid_amount_fmt'] = format_currency(d['paid_amount'], CURRENCY_SYMBOL)
            d['remaining_amount_fmt'] = format_currency(d['remaining_amount'], CURRENCY_SYMBOL)
            d['created_at'] = d['created_at'][:16] if d['created_at'] else ""

        self.table.set_data(data)

    def _view_invoice(self, data):
        """Action when user clicks the edit (view) button on an invoice."""
        inv_id = data['id']
        inv_num = data['invoice_number']
        
        # Here we would normally open a dialog showing items or print it directly.
        # Since PDF generation is working, let's just generate a PDF and open it.
        items = db.execute_query("SELECT product_name, quantity, unit_price, total_price FROM invoice_items WHERE invoice_id = ?", (inv_id,))
        
        if not items:
            show_message(self, "Error", "No items found for this invoice.", "error")
            return
            
        from utils.export import export_to_pdf
        import os, subprocess, sys
        
        headers = ["Product Name", "Quantity", "Unit Price", "Total Price"]
        rows = [[i['product_name'], str(i['quantity']), format_currency(i['unit_price'], ""), format_currency(i['total_price'], "")] for i in items]
        
        # Add summary rows
        rows.append(["", "", "Discount", format_currency(data['discount'], "")])
        rows.append(["", "", "Net Amount", format_currency(data['net_amount'], "")])
        rows.append(["", "", "Paid Amount", format_currency(data['paid_amount'], "")])
        rows.append(["", "", "Remaining", format_currency(data['remaining_amount'], "")])

        title = f"Invoice: {inv_num}\nParty: {data['party_name']}\nDate: {data['created_at']}"
        filepath = export_to_pdf(title, headers, rows, f"invoice_{inv_num}")
        
        if filepath:
            try:
                if os.name == 'nt':
                    os.startfile(filepath)
                else:
                    opener = "open" if sys.platform == "darwin" else "xdg-open"
                    subprocess.call([opener, filepath])
            except Exception as e:
                print(f"[WARNING] Could not open file automatically: {e}")
            
            show_message(self, "Success", f"Invoice printed to PDF: {filepath}", "success")
        else:
            show_message(self, "Error", "Failed to generate PDF.", "error")

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

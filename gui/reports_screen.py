# -*- coding: utf-8 -*-
"""
PRONET - Reports & Export Screen
شاشة التقارير وتصدير البيانات
"""

import os
import subprocess
import customtkinter as ctk
from datetime import datetime, timedelta

from config import COLORS, CURRENCY_SYMBOL
from locales.i18n import t
from services.report_service import ReportService
from utils.export import export_to_excel, export_to_pdf
from gui.components.dialogs import show_message


class ReportsScreen(ctk.CTkFrame):
    """
    Screen to generate and export business reports:
    - Sales Report
    - Purchases Report
    - Inventory Valuation
    - Profit & Loss
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 20))

        ctk.CTkLabel(
            header, text=f"📈  {t('sidebar.reports')}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # ── Main Content Container ──
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15)
        
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        # ── Controls Panel (Left) ──
        controls_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=12)
        controls_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ctk.CTkLabel(controls_card, text="⚙️ Report Parameters", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 15), padx=20, anchor="w")

        # Report Type
        ctk.CTkLabel(controls_card, text="Report Type", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        self.report_type_var = ctk.StringVar(value="sales")
        type_menu = ctk.CTkOptionMenu(
            controls_card, variable=self.report_type_var,
            values=["Sales Report", "Purchases Report", "Inventory Valuation", "Profit & Loss"],
            height=40, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"]
        )
        type_menu.pack(fill="x", padx=20)
        
        # We need a reverse map for internal value
        self.type_map = {
            "Sales Report": "sales",
            "Purchases Report": "purchases",
            "Inventory Valuation": "inventory",
            "Profit & Loss": "pnl"
        }

        # Date Range
        today_str = datetime.now().strftime("%Y-%m-%d")
        last_month_str = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        ctk.CTkLabel(controls_card, text="Start Date (YYYY-MM-DD)", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20, pady=(20, 2))
        self.start_date_ent = ctk.CTkEntry(controls_card, height=40, fg_color=COLORS["bg_dark"])
        self.start_date_ent.pack(fill="x", padx=20)
        self.start_date_ent.insert(0, last_month_str)

        ctk.CTkLabel(controls_card, text="End Date (YYYY-MM-DD)", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        self.end_date_ent = ctk.CTkEntry(controls_card, height=40, fg_color=COLORS["bg_dark"])
        self.end_date_ent.pack(fill="x", padx=20)
        self.end_date_ent.insert(0, today_str)

        ctk.CTkLabel(controls_card, text="* Dates are ignored for Inventory Valuation report.", font=ctk.CTkFont(size=10), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20, pady=(5, 10))

        # ── Export Actions Panel (Right) ──
        actions_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=12)
        actions_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(actions_card, text="📤 Export Options", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 15), padx=20, anchor="w")

        ctk.CTkButton(
            actions_card, text="📊 Export to Excel",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#107C41", hover_color="#0b5e31",
            height=55, corner_radius=10,
            command=self._export_excel
        ).pack(fill="x", padx=20, pady=(10, 15))

        ctk.CTkButton(
            actions_card, text="📄 Export to PDF",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#D32F2F", hover_color="#b71c1c",
            height=55, corner_radius=10,
            command=self._export_pdf
        ).pack(fill="x", padx=20, pady=(0, 15))

    def _get_params(self):
        rtype_label = self.report_type_var.get()
        rtype = self.type_map.get(rtype_label, "sales")
        start = self.start_date_ent.get().strip()
        end = self.end_date_ent.get().strip()
        return rtype, start, end

    def _fetch_data(self, rtype, start, end):
        if rtype == "sales":
            return ReportService.get_sales_report(start, end)
        elif rtype == "purchases":
            return ReportService.get_purchases_report(start, end)
        elif rtype == "inventory":
            return ReportService.get_inventory_report()
        elif rtype == "pnl":
            # PnL is dict, wrap in list for generic export
            data = ReportService.get_profit_loss_summary(start, end)
            return [data]
        return []

    def _export_excel(self):
        rtype, start, end = self._get_params()
        data = self._fetch_data(rtype, start, end)
        
        if not data:
            show_message(self, t("common.error"), "No data found for the selected period.", "error")
            return

        filepath = export_to_excel(data, f"{rtype}_report")
        if filepath:
            show_message(self, t("common.success"), f"Excel exported successfully!\nSaved to: {filepath}", "success")
            self._open_file(filepath)
        else:
            show_message(self, t("common.error"), "Failed to generate Excel file.", "error")

    def _export_pdf(self):
        rtype, start, end = self._get_params()
        data = self._fetch_data(rtype, start, end)
        
        if not data:
            show_message(self, t("common.error"), "No data found for the selected period.", "error")
            return

        # Prepare headers and rows for PDF table
        if isinstance(data, list) and len(data) > 0:
            headers = list(data[0].keys())
            rows = [[str(row.get(h, "")) for h in headers] for row in data]
            
            title = f"{self.report_type_var.get()}"
            if rtype != "inventory":
                title += f" ({start} to {end})"

            filepath = export_to_pdf(title, headers, rows, f"{rtype}_report")
            if filepath:
                show_message(self, t("common.success"), f"PDF exported successfully!\nSaved to: {filepath}", "success")
                self._open_file(filepath)
            else:
                show_message(self, t("common.error"), "Failed to generate PDF file.", "error")

    def _open_file(self, filepath):
        """Open the generated file using the default OS handler."""
        try:
            if os.name == 'nt':
                os.startfile(filepath)
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.call([opener, filepath])
        except Exception as e:
            print(f"[WARNING] Could not open file automatically: {e}")

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()

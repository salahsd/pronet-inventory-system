# -*- coding: utf-8 -*-
"""
PRONET - Settings Screen
شاشة إعدادات التطبيق
"""

import customtkinter as ctk
from config import COLORS
from locales.i18n import t
from services.settings_service import SettingsService
from gui.components.dialogs import show_message


class SettingsScreen(ctk.CTkFrame):
    """
    Application Settings:
    - Company Details (Name, Phone, Address)
    - Regional (Currency)
    - POS Preferences (Receipt Footer)
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.entries = {}
        self._create_widgets()
        self._load_settings()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 20))

        ctk.CTkLabel(
            header, text=f"⚙️  {t('sidebar.settings')}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # ── Content ──
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15)

        # Main Card
        card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="x", pady=10)

        # Fields configuration
        fields = [
            ("company_name", "Company Name", "PRONET Store"),
            ("company_phone", "Company Phone", ""),
            ("company_address", "Company Address", ""),
            ("currency_symbol", "Currency Symbol", "DA"),
            ("receipt_footer", "Receipt Footer Text", "Thank you for your visit!"),
            ("smtp_email", "System Email (Sender)", "your_email@gmail.com"),
            ("smtp_password", "Email App Password", "••••••••••••••••")
        ]

        for key, label_text, placeholder in fields:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=30, pady=(15, 5))

            ctk.CTkLabel(
                row, text=label_text, font=ctk.CTkFont(size=14, weight="bold"),
                width=180, anchor="w"
            ).pack(side="left")

            is_pwd = key == "smtp_password"
            ent = ctk.CTkEntry(
                row, height=40, font=ctk.CTkFont(size=14),
                fg_color=COLORS["bg_dark"], border_color=COLORS["border"],
                corner_radius=8, placeholder_text=placeholder,
                show="*" if is_pwd else ""
            )
            ent.pack(side="left", fill="x", expand=True, padx=(10, 0))
            
            self.entries[key] = ent

        # ── Actions ──
        actions_row = ctk.CTkFrame(card, fg_color="transparent")
        actions_row.pack(fill="x", padx=30, pady=(30, 20))

        ctk.CTkButton(
            actions_row, text="💾 Save Settings",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=45, corner_radius=8, width=200,
            command=self._save_settings
        ).pack(side="right")

    def _load_settings(self):
        """Fetch settings from DB and populate fields."""
        data = SettingsService.get_all()
        for key, ent in self.entries.items():
            val = data.get(key, "")
            ent.insert(0, val)

    def _save_settings(self):
        """Save settings to DB."""
        new_settings = {key: ent.get().strip() for key, ent in self.entries.items()}
        success = SettingsService.set_multiple(new_settings)
        
        if success:
            show_message(self, t("common.success"), "Settings saved successfully!\nNote: Some changes require restarting the app.", "success")
        else:
            show_message(self, t("common.error"), "Failed to save settings.", "error")

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self._load_settings()

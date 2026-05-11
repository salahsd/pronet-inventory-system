# -*- coding: utf-8 -*-
"""
PRONET - Settings Screen
شاشة إعدادات التطبيق
"""

import customtkinter as ctk
from tkinter import filedialog
from config import COLORS
from locales.i18n import t
from services.settings_service import SettingsService
from utils.backup_manager import BackupManager
from gui.components.dialogs import show_message, show_confirm


class SettingsScreen(ctk.CTkFrame):
    """
    Application Settings:
    - Company Details (Name, Phone, Address)
    - Regional (Currency)
    - POS Preferences (Receipt Footer)
    - SMTP Email Configuration
    - Database Backup & Restore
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

        # ════════════════════════════════════════
        # Card 1: General Settings
        # ════════════════════════════════════════
        card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="x", pady=10)

        ctk.CTkLabel(
            card, text="🏢  General Settings",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(fill="x", padx=30, pady=(20, 10))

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
            row.pack(fill="x", padx=30, pady=(10, 5))

            ctk.CTkLabel(
                row, text=label_text, font=ctk.CTkFont(size=14, weight="bold"),
                width=200, anchor="w"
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

        # Save Button
        actions_row = ctk.CTkFrame(card, fg_color="transparent")
        actions_row.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkButton(
            actions_row, text="💾 Save Settings",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=45, corner_radius=8, width=200,
            command=self._save_settings
        ).pack(side="right")

        # ════════════════════════════════════════
        # Card 2: Database Backup & Restore
        # ════════════════════════════════════════
        backup_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        backup_card.pack(fill="x", pady=(10, 20))

        ctk.CTkLabel(
            backup_card, text="💾  Database Backup & Restore",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(fill="x", padx=30, pady=(20, 5))

        ctk.CTkLabel(
            backup_card,
            text="Create backups of your database to prevent data loss.\nRestore from a previous backup if needed.",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"], anchor="w", justify="left"
        ).pack(fill="x", padx=30, pady=(0, 15))

        # Backup buttons row
        btn_row = ctk.CTkFrame(backup_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkButton(
            btn_row, text="📦 Create Backup",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#28a745", hover_color="#218838",
            height=45, corner_radius=8, width=180,
            command=self._create_backup
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row, text="📂 Export Backup To...",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["info"], hover_color=COLORS["primary"],
            height=45, corner_radius=8, width=200,
            command=self._export_backup
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row, text="🔄 Restore From File...",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["warning"], hover_color="#e0a800",
            text_color="#1a1a2e",
            height=45, corner_radius=8, width=200,
            command=self._restore_backup
        ).pack(side="left")

        # Backup history
        self.backup_list_frame = ctk.CTkFrame(backup_card, fg_color="transparent")
        self.backup_list_frame.pack(fill="x", padx=30, pady=(10, 20))
        self._refresh_backup_list()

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

    # ── Backup Methods ──

    def _create_backup(self):
        """Create a quick backup in default directory."""
        path = BackupManager.create_backup()
        if path:
            BackupManager.delete_old_backups(keep_count=10)
            show_message(self, t("common.success"), f"Backup created successfully!\n{path}", "success")
            self._refresh_backup_list()
        else:
            show_message(self, t("common.error"), "Failed to create backup.", "error")

    def _export_backup(self):
        """Export backup to a user-chosen location."""
        dest = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
            initialfile=f"pronet_backup.db",
            title="Export Backup To..."
        )
        if dest:
            path = BackupManager.create_backup(custom_path=dest)
            if path:
                show_message(self, t("common.success"), f"Backup exported to:\n{dest}", "success")
            else:
                show_message(self, t("common.error"), "Export failed.", "error")

    def _restore_backup(self):
        """Restore from a user-chosen backup file."""
        src = filedialog.askopenfilename(
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
            title="Select Backup File to Restore"
        )
        if src:
            confirmed = show_confirm(
                self, "⚠️ Restore Database",
                "This will REPLACE your current database with the selected backup.\n"
                "A safety copy of the current DB will be saved automatically.\n\n"
                "The application will need to be RESTARTED after restore.\n\n"
                "Are you sure you want to continue?"
            )
            if confirmed:
                success = BackupManager.restore_backup(src)
                if success:
                    show_message(self, t("common.success"),
                        "Database restored successfully!\n\nPlease RESTART the application now for changes to take effect.",
                        "success")
                else:
                    show_message(self, t("common.error"), "Restore failed.", "error")

    def _refresh_backup_list(self):
        """Show recent backups."""
        for w in self.backup_list_frame.winfo_children():
            w.destroy()

        backups = BackupManager.list_backups()
        if not backups:
            ctk.CTkLabel(
                self.backup_list_frame,
                text="No backups found yet. Create your first backup above!",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]
            ).pack(pady=5)
            return

        ctk.CTkLabel(
            self.backup_list_frame,
            text=f"📋 Recent Backups ({len(backups)}):",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(fill="x", pady=(5, 8))

        for b in backups[:5]:  # Show last 5
            row = ctk.CTkFrame(self.backup_list_frame, fg_color=COLORS["bg_dark"], corner_radius=6, height=35)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(
                row, text=f"📄 {b['filename']}",
                font=ctk.CTkFont(size=11), text_color=COLORS["text_primary"], anchor="w"
            ).pack(side="left", padx=10)

            ctk.CTkLabel(
                row, text=f"{b['size_mb']} MB  |  {b['date']}",
                font=ctk.CTkFont(size=11), text_color=COLORS["text_secondary"]
            ).pack(side="right", padx=10)

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self._load_settings()


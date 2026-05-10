# -*- coding: utf-8 -*-
"""
PRONET - Categories Management Screen
شاشة إدارة التصنيفات
"""

import customtkinter as ctk
from config import COLORS
from locales.i18n import t
from services.product_service import CategoryService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message, show_confirm


class CategoryFormDialog(ctk.CTkToplevel):
    """Dialog for adding/editing a category."""

    def __init__(self, master, category=None, on_save=None):
        super().__init__(master)
        self.category = category
        self.on_save = on_save
        self.result = None

        is_edit = category is not None
        title = t("categories.edit") if is_edit else t("categories.add")

        self.title(title)
        self.geometry("420x280")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center on parent
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 420) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 280) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        # ── Card ──
        card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=14,
                            border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=15, pady=15)

        # Title
        ctk.CTkLabel(card, text=f"🏷️  {title}",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color=COLORS["text_primary"]
                     ).pack(pady=(20, 15))

        # Name field
        name_frame = ctk.CTkFrame(card, fg_color="transparent")
        name_frame.pack(fill="x", padx=25, pady=(0, 8))

        ctk.CTkLabel(name_frame, text=t("categories.name"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.name_entry = ctk.CTkEntry(
            name_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text=t("categories.name")
        )
        self.name_entry.pack(fill="x", pady=(4, 0))

        # Description field
        desc_frame = ctk.CTkFrame(card, fg_color="transparent")
        desc_frame.pack(fill="x", padx=25, pady=(0, 8))

        ctk.CTkLabel(desc_frame, text=t("categories.description"),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_secondary"], anchor="w"
                     ).pack(fill="x")

        self.desc_entry = ctk.CTkEntry(
            desc_frame, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8,
            placeholder_text=t("categories.description")
        )
        self.desc_entry.pack(fill="x", pady=(4, 0))

        # Pre-fill if editing
        if is_edit:
            self.name_entry.insert(0, category.get('name', ''))
            self.desc_entry.insert(0, category.get('description', ''))

        # Buttons
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=25, pady=(10, 20))

        ctk.CTkButton(
            btn_frame, text=f"✖  {t('common.cancel')}",
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], height=38, corner_radius=8,
            command=self._cancel
        ).pack(side="left", expand=True, padx=(0, 5), fill="x")

        ctk.CTkButton(
            btn_frame, text=f"💾  {t('common.save')}",
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=38, corner_radius=8, font=ctk.CTkFont(weight="bold"),
            command=self._save
        ).pack(side="right", expand=True, padx=(5, 0), fill="x")

        self.name_entry.focus()
        self.bind("<Return>", lambda e: self._save())
        self.bind("<Escape>", lambda e: self._cancel())

    def _save(self):
        name = self.name_entry.get().strip()
        if not name:
            show_message(self, t("common.error"), t("login.error_empty"), "error")
            return

        desc = self.desc_entry.get().strip()

        if self.category:  # Edit mode
            success = CategoryService.update(self.category['id'], name, desc)
            if success:
                self.result = "updated"
            else:
                show_message(self, t("common.error"), "Failed to update", "error")
                return
        else:  # Add mode
            new_id = CategoryService.create(name, desc)
            if new_id:
                self.result = "created"
            else:
                show_message(self, t("common.error"), "Failed to create (name may already exist)", "error")
                return

        if self.on_save:
            self.on_save()
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.grab_release()
        self.destroy()


class CategoriesScreen(ctk.CTkFrame):
    """Categories management screen with CRUD operations."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        """Build the categories screen layout."""
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"🏷️  {t('categories.title')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        # Add button
        ctk.CTkButton(
            header, text=f"➕  {t('categories.add')}",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=COLORS["success"], hover_color="#388E3C",
            height=38, corner_radius=10, width=160,
            command=self._add_category
        ).pack(side="right")

        # ── Search Bar ──
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=15, pady=(0, 10))

        self.search_entry = ctk.CTkEntry(
            search_frame, height=38, font=ctk.CTkFont(size=13),
            placeholder_text=f"🔍  {t('common.search')}...",
            fg_color=COLORS["bg_card"], border_color=COLORS["border"],
            corner_radius=10
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': t('common.id'), 'width': 60, 'anchor': 'center'},
            {'key': 'name', 'title': t('categories.name'), 'width': 250, 'anchor': 'w', 'expand': True},
            {'key': 'description', 'title': t('categories.description'), 'width': 300, 'anchor': 'w', 'expand': True},
            {'key': 'product_count', 'title': t('categories.product_count'), 'width': 120, 'anchor': 'center'},
        ]

        self.table = DataTable(self, columns=columns, show_actions=True)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.table.on_edit = self._edit_category
        self.table.on_delete = self._delete_category

    def _add_category(self):
        """Open dialog to add a new category."""
        CategoryFormDialog(self, on_save=self.refresh)

    def _edit_category(self, data):
        """Open dialog to edit a category."""
        CategoryFormDialog(self, category=data, on_save=self.refresh)

    def _delete_category(self, data):
        """Delete a category after confirmation."""
        confirmed = show_confirm(
            self,
            t("categories.delete"),
            t("categories.confirm_delete")
        )
        if confirmed:
            success = CategoryService.delete(data['id'])
            if success:
                show_message(self, t("common.success"), t("categories.deleted_success"), "success")
                self.refresh()

    def _on_search(self):
        """Filter categories by search query."""
        query = self.search_entry.get().strip()
        if query:
            data = CategoryService.search(query)
        else:
            data = CategoryService.get_all()
        self.table.set_data(data)

    def refresh(self):
        """Reload categories data."""
        data = CategoryService.get_all()
        self.table.set_data(data)

    def update_language(self):
        """Rebuild on language change."""
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

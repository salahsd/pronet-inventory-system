# -*- coding: utf-8 -*-
"""
PRONET - Users Management Screen
شاشة إدارة المستخدمين والصلاحيات
"""

import customtkinter as ctk

from config import COLORS, ROLES
from locales.i18n import t, i18n
from services.auth_service import AuthService
from gui.components.data_table import DataTable
from gui.components.dialogs import show_message, show_confirm


class UserFormDialog(ctk.CTkToplevel):
    """Dialog for creating/editing a user."""

    def __init__(self, master, user_data=None, on_save=None):
        super().__init__(master)
        self.user_data = user_data
        self.on_save = on_save
        self.is_edit = user_data is not None

        title = "Edit User" if self.is_edit else "Add New User"
        self.title(title)
        self.geometry("450x650")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 450) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 650) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        container = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            container, text=f"👤 {self.title()}",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text_primary"]
        ).pack(pady=(20, 20))

        # Username
        ctk.CTkLabel(container, text="Username", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.username_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"])
        self.username_ent.pack(fill="x", padx=30)
        if self.is_edit:
            self.username_ent.insert(0, self.user_data['username'])
            self.username_ent.configure(state="disabled") # Don't allow changing username

        # Full Name
        ctk.CTkLabel(container, text="Full Name", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.fullname_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"])
        self.fullname_ent.pack(fill="x", padx=30)
        if self.is_edit:
            self.fullname_ent.insert(0, self.user_data['full_name'])

        # Email
        ctk.CTkLabel(container, text="Email (For Admins)", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.email_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"])
        self.email_ent.pack(fill="x", padx=30)
        if self.is_edit:
            self.email_ent.insert(0, self.user_data.get('email', ''))

        # Role
        ctk.CTkLabel(container, text="Role / Permissions", font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        
        # Build roles list (Admin, Cashier, Storekeeper)
        self.roles_map = {r: AuthService.get_role_name(r, i18n.get_language()) for r in ROLES.keys()}
        self.reverse_roles_map = {v: k for k, v in self.roles_map.items()}
        
        self.role_var = ctk.StringVar(value=self.roles_map.get(self.user_data['role'] if self.is_edit else 'cashier'))
        self.role_menu = ctk.CTkOptionMenu(
            container, values=list(self.roles_map.values()), variable=self.role_var,
            height=35, fg_color=COLORS["bg_dark"], button_color=COLORS["primary"]
        )
        self.role_menu.pack(fill="x", padx=30)

        # Password (required for new, optional for edit)
        pass_lbl = "Password (leave blank to keep current)" if self.is_edit else "Password"
        ctk.CTkLabel(container, text=pass_lbl, font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=30, pady=(10, 2))
        self.password_ent = ctk.CTkEntry(container, height=35, fg_color=COLORS["bg_dark"], show="*")
        self.password_ent.pack(fill="x", padx=30)

        # Is Active (only for edit)
        if self.is_edit:
            self.active_var = ctk.IntVar(value=self.user_data['is_active'])
            self.active_chk = ctk.CTkCheckBox(
                container, text="Account Active", variable=self.active_var,
                text_color=COLORS["text_primary"], fg_color=COLORS["primary"]
            )
            self.active_chk.pack(anchor="w", padx=30, pady=(15, 0))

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
        username = self.username_ent.get().strip()
        fullname = self.fullname_ent.get().strip()
        email = self.email_ent.get().strip()
        role = self.reverse_roles_map[self.role_var.get()]
        password = self.password_ent.get()

        if not fullname:
            show_message(self, t("common.error"), "Full name is required", "error")
            return

        if self.is_edit:
            is_active = bool(self.active_var.get())
            pwd_to_update = password if password else None
            success = AuthService.update_user(self.user_data['id'], full_name=fullname, email=email, role=role, is_active=is_active, password=pwd_to_update)
            if success:
                if self.on_save: self.on_save()
                self.destroy()
            else:
                show_message(self, t("common.error"), "Failed to update user", "error")
        else:
            if not username or not password:
                show_message(self, t("common.error"), "Username and password are required", "error")
                return
            new_id = AuthService.create_user(username, password, fullname, role, email=email)
            if new_id:
                if self.on_save: self.on_save()
                self.destroy()
            else:
                show_message(self, t("common.error"), "Failed to create user. Username might already exist.", "error")


class UsersScreen(ctk.CTkFrame):
    """Screen for managing users and roles."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header, text=f"👥  {t('sidebar.users')}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_primary"], anchor="w"
        ).pack(side="left")

        ctk.CTkButton(
            header, text=f"➕ Add User",
            font=ctk.CTkFont(weight="bold"),
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            height=38, corner_radius=8,
            command=self._add_user
        ).pack(side="right")

        # ── Data Table ──
        columns = [
            {'key': 'id', 'title': "ID", 'width': 50, 'anchor': 'center'},
            {'key': 'username', 'title': "Username", 'width': 120, 'anchor': 'w'},
            {'key': 'full_name', 'title': "Full Name", 'width': 150, 'anchor': 'w', 'expand': True},
            {'key': 'email', 'title': "Email", 'width': 180, 'anchor': 'w'},
            {'key': 'role_fmt', 'title': "Role", 'width': 120, 'anchor': 'center'},
            {'key': 'status', 'title': "Status", 'width': 100, 'anchor': 'center'}
        ]

        self.table = DataTable(self, columns=columns, show_actions=True)
        self.table.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.table.on_edit = self._edit_user
        self.table.on_delete = self._delete_user

    def _add_user(self):
        UserFormDialog(self, on_save=self.refresh)

    def _edit_user(self, data):
        UserFormDialog(self, user_data=data, on_save=self.refresh)

    def _delete_user(self, data):
        confirmed = show_confirm(self, "Delete User", f"Are you sure you want to delete {data['username']}?")
        if confirmed:
            success = AuthService.delete_user(data['id'])
            if success:
                show_message(self, t("common.success"), "User deleted successfully", "success")
                self.refresh()
            else:
                show_message(self, t("common.error"), "Could not delete user. (Cannot delete yourself or the last Admin)", "error")

    def refresh(self):
        data = AuthService.get_all_users()
        lang = i18n.get_language()
        
        for d in data:
            d['role_fmt'] = AuthService.get_role_name(d['role'], lang)
            d['status'] = "🟢 Active" if d['is_active'] else "🔴 Disabled"
            d['created_at'] = d['created_at'][:16] if d['created_at'] else ""
                
        self.table.set_data(data)

    def update_language(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._create_widgets()
        self.refresh()

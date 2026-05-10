# -*- coding: utf-8 -*-
"""
PRONET - Sidebar Navigation Component
القائمة الجانبية للتنقل
"""

import customtkinter as ctk
from config import COLORS, APP_NAME
from locales.i18n import i18n, t
from services.auth_service import AuthService


class Sidebar(ctk.CTkFrame):
    """
    Modern sidebar navigation with icons, active state highlighting,
    collapsible design, and role-based menu filtering.
    """

    # Menu items: (icon, translation_key, screen_id, required_permission)
    MENU_ITEMS = [
        ("📊", "sidebar.dashboard", "dashboard", None),
        ("🛒", "sidebar.pos", "pos", "pos"),
        ("📦", "sidebar.products", "products", "products"),
        ("🏷️", "sidebar.categories", "categories", "categories"),
        ("📋", "sidebar.inventory", "inventory", "inventory"),
        ("🧾", "sidebar.invoices", "invoices", "invoices"),
        ("🛍️", "sidebar.purchases", "purchases", "purchases"),
        ("👥", "sidebar.customers", "customers", "view_customers"),
        ("🏭", "sidebar.suppliers", "suppliers", "suppliers"),
        ("💰", "sidebar.treasury", "treasury", "treasury"),
        ("📈", "sidebar.reports", "reports", "reports"),
        ("👤", "sidebar.users", "users", "users"),
    ]

    def __init__(self, master, on_navigate, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_sidebar"],
            corner_radius=0,
            width=240,
            **kwargs
        )
        self.on_navigate = on_navigate
        self.active_screen = "dashboard"
        self.menu_buttons = {}
        self.is_collapsed = False

        self.pack_propagate(False)
        self._create_widgets()

    def _create_widgets(self):
        """Build sidebar layout."""
        # ── Logo Section ──
        logo_frame = ctk.CTkFrame(self, fg_color="transparent", height=70)
        logo_frame.pack(fill="x", padx=10, pady=(15, 5))
        logo_frame.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(
            logo_frame,
            text=f"💼  {APP_NAME}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["primary_light"],
            anchor="center"
        )
        self.logo_label.pack(expand=True)

        # Separator
        sep = ctk.CTkFrame(self, fg_color=COLORS["border"], height=1)
        sep.pack(fill="x", padx=15, pady=(5, 10))

        # ── Scrollable Menu Area ──
        self.menu_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["primary"],
        )
        self.menu_scroll.pack(fill="both", expand=True, padx=5, pady=5)

        # Build menu items
        self._build_menu()

        # ── Bottom Section ──
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=10, pady=(5, 10))

        # Separator
        sep2 = ctk.CTkFrame(bottom_frame, fg_color=COLORS["border"], height=1)
        sep2.pack(fill="x", padx=5, pady=(0, 8))

        # User info
        user = AuthService.get_current_user()
        if user:
            user_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
            user_frame.pack(fill="x", padx=5, pady=(0, 8))

            # Avatar circle
            avatar = ctk.CTkLabel(
                user_frame,
                text="👤",
                font=ctk.CTkFont(size=16),
                width=32,
                height=32,
            )
            avatar.pack(side="left", padx=(0, 8))

            user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
            user_info.pack(side="left", fill="x", expand=True)

            name_label = ctk.CTkLabel(
                user_info,
                text=user['full_name'],
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_primary"],
                anchor="w"
            )
            name_label.pack(fill="x")

            role_label = ctk.CTkLabel(
                user_info,
                text=AuthService.get_role_name(user['role'],
                                               lang=i18n.get_language()),
                font=ctk.CTkFont(size=10),
                text_color=COLORS["text_secondary"],
                anchor="w"
            )
            role_label.pack(fill="x")

        # Settings button
        settings_btn = ctk.CTkButton(
            bottom_frame,
            text=f"⚙️  {t('sidebar.settings')}",
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color="#1a3a5c",
            text_color=COLORS["text_secondary"],
            anchor="w",
            height=35,
            corner_radius=8,
            command=lambda: self._navigate("settings")
        )
        if AuthService.has_permission("settings"):
            settings_btn.pack(fill="x", padx=5, pady=2)

        # Logout button
        logout_btn = ctk.CTkButton(
            bottom_frame,
            text=f"🚪  {t('sidebar.logout')}",
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color="#5c1a1a",
            text_color=COLORS["danger"],
            anchor="w",
            height=35,
            corner_radius=8,
            command=lambda: self._navigate("logout")
        )
        logout_btn.pack(fill="x", padx=5, pady=2)

    def _build_menu(self):
        """Create menu buttons based on user permissions."""
        for icon, text_key, screen_id, permission in self.MENU_ITEMS:
            # Check permission
            if permission and not AuthService.has_permission(permission):
                continue

            is_active = screen_id == self.active_screen

            btn = ctk.CTkButton(
                self.menu_scroll,
                text=f"{icon}  {t(text_key)}",
                font=ctk.CTkFont(size=13, weight="bold" if is_active else "normal"),
                fg_color=COLORS["primary"] if is_active else "transparent",
                hover_color=COLORS["primary_dark"] if is_active else "#1a3a5c",
                text_color="white" if is_active else COLORS["text_secondary"],
                anchor="w",
                height=40,
                corner_radius=10,
                command=lambda sid=screen_id: self._navigate(sid)
            )
            btn.pack(fill="x", padx=5, pady=2)
            self.menu_buttons[screen_id] = btn

    def _navigate(self, screen_id):
        """Handle navigation to a screen."""
        if screen_id == self.active_screen and screen_id != "logout":
            return

        # Update active states
        old_active = self.active_screen
        self.active_screen = screen_id

        # Update button styles
        if old_active in self.menu_buttons:
            self.menu_buttons[old_active].configure(
                fg_color="transparent",
                hover_color="#1a3a5c",
                text_color=COLORS["text_secondary"],
                font=ctk.CTkFont(size=13)
            )

        if screen_id in self.menu_buttons:
            self.menu_buttons[screen_id].configure(
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_dark"],
                text_color="white",
                font=ctk.CTkFont(size=13, weight="bold")
            )

        # Notify parent
        self.on_navigate(screen_id)

    def set_active(self, screen_id):
        """Programmatically set active screen."""
        self._navigate(screen_id)

    def update_language(self):
        """Refresh all text when language changes."""
        # Rebuild menu
        for widget in self.menu_scroll.winfo_children():
            widget.destroy()
        self.menu_buttons.clear()
        self._build_menu()

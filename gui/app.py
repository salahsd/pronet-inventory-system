# -*- coding: utf-8 -*-
"""
PRONET - Main Application Window
النافذة الرئيسية للتطبيق مع التنقل بين الشاشات
"""

import customtkinter as ctk
import sys

from config import (
    APP_NAME, COLORS, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    THEME_MODE, COLOR_THEME
)
from locales.i18n import i18n, t
from services.auth_service import AuthService
from gui.components.sidebar import Sidebar
from gui.components.topbar import TopBar
from gui.components.dialogs import show_confirm
from gui.dashboard import DashboardScreen
from gui.products_screen import ProductsScreen
from gui.categories_screen import CategoriesScreen
from gui.inventory_screen import InventoryScreen
from gui.pos_screen import POSScreen
from gui.purchases_screen import PurchasesScreen
from gui.invoices_screen import InvoicesScreen
from gui.customers_screen import CustomersScreen
from gui.suppliers_screen import SuppliersScreen
from gui.users_screen import UsersScreen
from gui.treasury_screen import TreasuryScreen
from gui.reports_screen import ReportsScreen
from gui.settings_screen import SettingsScreen




class MainApp(ctk.CTk):
    """
    Main application window with sidebar navigation and content area.
    Manages screen switching and language updates.
    """

    # Screen title and icon mapping
    SCREEN_META = {
        "dashboard": {"title_key": "sidebar.dashboard", "icon": "📊"},
        "pos": {"title_key": "sidebar.pos", "icon": "🛒"},
        "products": {"title_key": "sidebar.products", "icon": "📦"},
        "categories": {"title_key": "sidebar.categories", "icon": "🏷️"},
        "inventory": {"title_key": "sidebar.inventory", "icon": "📋"},
        "invoices": {"title_key": "sidebar.invoices", "icon": "🧾"},
        "purchases": {"title_key": "sidebar.purchases", "icon": "🛍️"},
        "customers": {"title_key": "sidebar.customers", "icon": "👥"},
        "suppliers": {"title_key": "sidebar.suppliers", "icon": "🏭"},
        "treasury": {"title_key": "sidebar.treasury", "icon": "💰"},
        "reports": {"title_key": "sidebar.reports", "icon": "📈"},
        "users": {"title_key": "sidebar.users", "icon": "👤"},
        "settings": {"title_key": "sidebar.settings", "icon": "⚙️"},
    }

    def __init__(self, user: dict):
        super().__init__()
        self.current_user = user
        self.current_screen_id = None
        self.current_screen_widget = None
        self.screens_cache = {}

        self._setup_window()
        self._create_layout()
        
        # Navigate to dashboard
        self.navigate_to("dashboard")

    def _setup_window(self):
        """Configure the main window."""
        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme(COLOR_THEME)

        self.title(f"{APP_NAME} - {t('app_description')}")
        self.geometry(f"{WINDOW_MIN_WIDTH}x{WINDOW_MIN_HEIGHT}")
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.configure(fg_color=COLORS["bg_dark"])

        # Maximize on start
        try:
            self.state("zoomed")
        except Exception:
            pass

        # Handle close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_layout(self):
        """Build the main application layout: sidebar + content area."""
        # ── Main container ──
        self.main_container = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.main_container.pack(fill="both", expand=True)

        # ── Sidebar (left) ──
        self.sidebar = Sidebar(self.main_container, on_navigate=self._on_navigate)
        self.sidebar.pack(side="left", fill="y")

        # ── Right section (topbar + content) ──
        right_section = ctk.CTkFrame(self.main_container, fg_color="transparent", corner_radius=0)
        right_section.pack(side="right", fill="both", expand=True)

        # Top bar
        self.topbar = TopBar(right_section, on_language_change=self._on_language_change)
        self.topbar.pack(fill="x")

        # Separator under topbar
        sep = ctk.CTkFrame(right_section, fg_color=COLORS["border"], height=1, corner_radius=0)
        sep.pack(fill="x")

        # Content area
        self.content_area = ctk.CTkFrame(
            right_section,
            fg_color=COLORS["bg_dark"],
            corner_radius=0
        )
        self.content_area.pack(fill="both", expand=True)

    def navigate_to(self, screen_id: str):
        """Switch to a different screen."""
        if screen_id == "logout":
            self._handle_logout()
            return

        if screen_id == self.current_screen_id:
            # Refresh current screen
            if self.current_screen_widget and hasattr(self.current_screen_widget, 'refresh'):
                self.current_screen_widget.refresh()
            return

        # Update topbar title
        meta = self.SCREEN_META.get(screen_id, {})
        title = t(meta.get("title_key", screen_id))
        icon = meta.get("icon", "")
        self.topbar.set_title(title, icon)

        # Clear current screen
        if self.current_screen_widget:
            self.current_screen_widget.pack_forget()

        # Load or create screen
        screen = self._get_or_create_screen(screen_id)

        if screen:
            screen.pack(fill="both", expand=True)
            self.current_screen_widget = screen
            self.current_screen_id = screen_id

            # Refresh data if screen supports it
            if hasattr(screen, 'refresh'):
                screen.refresh()

    def _get_or_create_screen(self, screen_id: str):
        """Get cached screen or create a new one."""
        if screen_id in self.screens_cache:
            return self.screens_cache[screen_id]

        screen = None

        if screen_id == "dashboard":
            screen = DashboardScreen(self.content_area)
        elif screen_id == "pos":
            screen = POSScreen(self.content_area)
        elif screen_id == "products":
            screen = ProductsScreen(self.content_area)
        elif screen_id == "categories":
            screen = CategoriesScreen(self.content_area)
        elif screen_id == "inventory":
            screen = InventoryScreen(self.content_area)
        elif screen_id == "invoices":
            screen = InvoicesScreen(self.content_area)
        elif screen_id == "purchases":
            screen = PurchasesScreen(self.content_area)
        elif screen_id == "customers":
            screen = CustomersScreen(self.content_area)
        elif screen_id == "suppliers":
            screen = SuppliersScreen(self.content_area)
        elif screen_id == "treasury":
            screen = TreasuryScreen(self.content_area)
        elif screen_id == "reports":
            screen = ReportsScreen(self.content_area)
        elif screen_id == "users":
            screen = UsersScreen(self.content_area)
        elif screen_id == "settings":
            screen = SettingsScreen(self.content_area)
        else:
            screen = self._create_placeholder_screen("❓", screen_id)

        if screen:
            self.screens_cache[screen_id] = screen

        return screen

    def _create_placeholder_screen(self, icon: str, title: str) -> ctk.CTkFrame:
        """Create a placeholder screen for unimplemented features."""
        frame = ctk.CTkFrame(self.content_area, fg_color="transparent")

        # Centered content
        center = ctk.CTkFrame(frame, fg_color="transparent")
        center.place(relx=0.5, rely=0.4, anchor="center")

        ctk.CTkLabel(
            center, text=icon,
            font=ctk.CTkFont(size=64)
        ).pack()

        ctk.CTkLabel(
            center, text=title,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text_primary"]
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            center,
            text="🚧  This screen will be implemented in the next phase",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        ).pack(pady=5)

        # Add a nice animated border card
        info_card = ctk.CTkFrame(
            center,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["primary"]
        )
        info_card.pack(pady=20, padx=20)

        ctk.CTkLabel(
            info_card,
            text="⏳  سيتم تنفيذ هذه الشاشة في المرحلة القادمة",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["warning"],
        ).pack(padx=30, pady=15)

        return frame

    def _on_navigate(self, screen_id: str):
        """Handle sidebar navigation callback."""
        self.navigate_to(screen_id)

    def _on_language_change(self, lang_code: str):
        """Handle language change from topbar."""
        # Clear screen cache to force rebuild with new language
        for screen in self.screens_cache.values():
            if hasattr(screen, 'update_language'):
                screen.update_language()
        
        # Clear cache and rebuild
        self.screens_cache.clear()
        
        # Update window title
        self.title(f"{APP_NAME} - {t('app_description')}")
        
        # Rebuild sidebar
        self.sidebar.destroy()
        self.sidebar = Sidebar(self.main_container, on_navigate=self._on_navigate)
        self.sidebar.pack(side="left", fill="y", before=self.main_container.winfo_children()[0])
        
        # Update topbar
        self.topbar.update_language()
        
        # Re-navigate to current screen
        current = self.current_screen_id
        self.current_screen_id = None
        self.current_screen_widget = None
        self.navigate_to(current or "dashboard")

    def _handle_logout(self):
        """Handle logout with confirmation."""
        confirmed = show_confirm(
            self,
            t("sidebar.logout"),
            "هل أنت متأكد من تسجيل الخروج؟\nÊtes-vous sûr de vouloir vous déconnecter?"
        )
        if confirmed:
            AuthService.logout()
            self.screens_cache.clear()
            self.destroy()
            
            # Restart with login
            from gui.login_window import LoginWindow
            root = ctk.CTk()
            root.withdraw()
            
            def on_login(user):
                root.destroy()
                app = MainApp(user)
                app.mainloop()
            
            login = LoginWindow(root, on_login_success=on_login)
            root.mainloop()

    def _on_close(self):
        """Handle window close."""
        self.destroy()
        sys.exit(0)

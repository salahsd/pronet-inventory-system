# -*- coding: utf-8 -*-
"""
PRONET - Top Bar Component
الشريط العلوي مع معلومات المستخدم ومحول اللغة
"""

import customtkinter as ctk
from datetime import datetime

from config import COLORS, SUPPORTED_LANGUAGES
from locales.i18n import i18n, t
from services.auth_service import AuthService


class TopBar(ctk.CTkFrame):
    """
    Top navigation bar with:
    - Current page title
    - Search bar
    - Language switcher
    - Date/Time display
    - User quick info
    """

    def __init__(self, master, on_language_change=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_card"],
            corner_radius=0,
            height=55,
            **kwargs
        )
        self.on_language_change = on_language_change
        self.pack_propagate(False)
        self._current_title = t("dashboard.title")
        self._create_widgets()
        self._update_clock()

    def _create_widgets(self):
        """Build top bar layout."""
        # ── Left: Page Title ──
        self.title_label = ctk.CTkLabel(
            self,
            text=f"  {self._current_title}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self.title_label.pack(side="left", padx=(20, 10))

        # ── Right Section ──
        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.pack(side="right", padx=15)

        # Clock
        self.clock_label = ctk.CTkLabel(
            right_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.clock_label.pack(side="right", padx=(15, 0))

        # Separator
        sep = ctk.CTkFrame(right_frame, fg_color=COLORS["border"], width=1, height=25)
        sep.pack(side="right", padx=10)

        # Language dropdown
        lang_values = [f"{info['flag']} {info['name']}" for info in SUPPORTED_LANGUAGES.values()]
        current_lang = i18n.get_language()
        current_display = f"{SUPPORTED_LANGUAGES[current_lang]['flag']} {SUPPORTED_LANGUAGES[current_lang]['name']}"

        self.lang_menu = ctk.CTkOptionMenu(
            right_frame,
            values=lang_values,
            command=self._on_lang_selected,
            width=130,
            height=30,
            font=ctk.CTkFont(size=11),
            fg_color=COLORS["bg_dark"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            dropdown_fg_color=COLORS["bg_card"],
            corner_radius=8
        )
        self.lang_menu.set(current_display)
        self.lang_menu.pack(side="right", padx=5)

        # Separator
        sep2 = ctk.CTkFrame(right_frame, fg_color=COLORS["border"], width=1, height=25)
        sep2.pack(side="right", padx=10)

        # Notification bell (placeholder)
        notif_btn = ctk.CTkButton(
            right_frame,
            text="🔔",
            width=35,
            height=35,
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            hover_color=COLORS["bg_dark"],
            corner_radius=8,
            command=self._show_notifications
        )
        notif_btn.pack(side="right", padx=2)

    def set_title(self, title: str, icon: str = ""):
        """Update the page title."""
        self._current_title = title
        display = f"{icon}  {title}" if icon else title
        self.title_label.configure(text=display)

    def _on_lang_selected(self, value):
        """Handle language selection from dropdown."""
        # Find the language code from display value
        for code, info in SUPPORTED_LANGUAGES.items():
            display = f"{info['flag']} {info['name']}"
            if display == value:
                i18n.set_language(code)
                if self.on_language_change:
                    self.on_language_change(code)
                break

    def _update_clock(self):
        """Update the clock display every second."""
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y-%m-%d")
        self.clock_label.configure(text=f"📅 {date_str}  🕐 {time_str}")
        self.after(1000, self._update_clock)

    def _show_notifications(self):
        """Show notifications panel (placeholder)."""
        pass

    def update_language(self):
        """Refresh texts when language changes."""
        current_lang = i18n.get_language()
        current_display = f"{SUPPORTED_LANGUAGES[current_lang]['flag']} {SUPPORTED_LANGUAGES[current_lang]['name']}"
        self.lang_menu.set(current_display)

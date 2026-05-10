# -*- coding: utf-8 -*-
"""
PRONET - Login Window
شاشة تسجيل الدخول الاحترافية
"""

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont
import os
import sys

from config import (
    APP_NAME, APP_VERSION, COLORS,
    LOGIN_WINDOW_WIDTH, LOGIN_WINDOW_HEIGHT,
    ASSETS_DIR, SUPPORTED_LANGUAGES
)
from locales.i18n import i18n, t
from services.auth_service import AuthService


class LoginWindow(ctk.CTkToplevel):
    """
    Modern login window with gradient background,
    language selector, and animated feedback.
    """

    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.on_login_success = on_login_success
        self._setup_window()
        self._create_widgets()
        
        # Focus on username field
        self.after(100, lambda: self.username_entry.focus())

    def _setup_window(self):
        """Configure window properties."""
        self.title(f"{APP_NAME} - {t('login.title')}")
        self.geometry(f"{LOGIN_WINDOW_WIDTH}x{LOGIN_WINDOW_HEIGHT}")
        self.resizable(False, False)
        
        # Center the window on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() - LOGIN_WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - LOGIN_WINDOW_HEIGHT) // 2
        self.geometry(f"+{x}+{y}")
        
        # Make it modal
        self.transient(self.master)
        self.grab_set()
        
        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Configure colors
        self.configure(fg_color=COLORS["bg_dark"])

    def _create_widgets(self):
        """Build the login interface."""
        # ── Main Container ──
        main_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        main_frame.pack(fill="both", expand=True, padx=40, pady=30)

        # ── Language Selector (top-right) ──
        lang_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        lang_frame.pack(fill="x", pady=(0, 10))

        self.lang_var = ctk.StringVar(value=i18n.get_language())
        for code, info in SUPPORTED_LANGUAGES.items():
            btn = ctk.CTkButton(
                lang_frame,
                text=f"{info['flag']} {info['name']}",
                width=100,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color=COLORS["primary"] if code == i18n.get_language() else "transparent",
                hover_color=COLORS["primary_dark"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=6,
                command=lambda c=code: self._change_language(c)
            )
            btn.pack(side="left" if code != "ar" else "right", padx=3)

        # ── Logo / App Name Section ──
        logo_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        logo_frame.pack(fill="x", pady=(20, 10))

        # App icon (gradient circle with initials)
        self._create_logo(logo_frame)

        # App name
        app_name_label = ctk.CTkLabel(
            logo_frame,
            text=APP_NAME,
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color=COLORS["primary_light"]
        )
        app_name_label.pack(pady=(10, 0))

        # Subtitle
        subtitle_label = ctk.CTkLabel(
            logo_frame,
            text=t("app_description"),
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        subtitle_label.pack(pady=(2, 0))

        # Version
        version_label = ctk.CTkLabel(
            logo_frame,
            text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=10),
            text_color="#666"
        )
        version_label.pack(pady=(2, 15))

        # ── Login Card ──
        card = ctk.CTkFrame(
            main_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"]
        )
        card.pack(fill="x", pady=(0, 10))

        # Card title
        card_title = ctk.CTkLabel(
            card,
            text=t("login.title"),
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        card_title.pack(pady=(25, 20))

        # ── Username Field ──
        username_frame = ctk.CTkFrame(card, fg_color="transparent")
        username_frame.pack(fill="x", padx=30, pady=(0, 5))

        username_label = ctk.CTkLabel(
            username_frame,
            text=f"👤  {t('login.username')}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        username_label.pack(fill="x", pady=(0, 5))

        self.username_entry = ctk.CTkEntry(
            username_frame,
            height=42,
            font=ctk.CTkFont(size=14),
            placeholder_text=t("login.username"),
            border_color=COLORS["border"],
            fg_color="#0D1B2A",
            corner_radius=10
        )
        self.username_entry.pack(fill="x")

        # ── Password Field ──
        password_frame = ctk.CTkFrame(card, fg_color="transparent")
        password_frame.pack(fill="x", padx=30, pady=(10, 5))

        password_label = ctk.CTkLabel(
            password_frame,
            text=f"🔒  {t('login.password')}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        password_label.pack(fill="x", pady=(0, 5))

        self.password_entry = ctk.CTkEntry(
            password_frame,
            height=42,
            font=ctk.CTkFont(size=14),
            placeholder_text=t("login.password"),
            show="●",
            border_color=COLORS["border"],
            fg_color="#0D1B2A",
            corner_radius=10
        )
        self.password_entry.pack(fill="x")
        self.password_entry.bind("<Return>", lambda e: self._handle_login())

        # ── Show Password Toggle ──
        self.show_password_var = ctk.BooleanVar(value=False)
        show_pass_cb = ctk.CTkCheckBox(
            card,
            text=t("login.remember_me"),
            variable=self.show_password_var,
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            corner_radius=4,
            checkbox_width=18,
            checkbox_height=18,
        )
        show_pass_cb.pack(padx=30, pady=(8, 5), anchor="w")

        # ── Error Message ──
        self.error_label = ctk.CTkLabel(
            card,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["danger"],
            height=20
        )
        self.error_label.pack(padx=30, pady=(5, 5))

        # ── Login Button ──
        self.login_btn = ctk.CTkButton(
            card,
            text=f"🚀  {t('login.login_btn')}",
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            corner_radius=10,
            command=self._handle_login
        )
        self.login_btn.pack(fill="x", padx=30, pady=(5, 25))

        # ── Footer ──
        footer = ctk.CTkLabel(
            main_frame,
            text="© 2026 PRONET - All Rights Reserved",
            font=ctk.CTkFont(size=10),
            text_color="#555"
        )
        footer.pack(side="bottom", pady=(10, 0))

    def _create_logo(self, parent):
        """Create a gradient logo icon."""
        size = 80
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Draw gradient circle
        for i in range(size // 2):
            ratio = i / (size // 2)
            r = int(30 + (66 - 30) * ratio)
            g = int(136 + (75 - 136) * ratio)
            b = int(229 + (162 - 229) * ratio)
            draw.ellipse(
                [size // 2 - i - 1, size // 2 - i - 1,
                 size // 2 + i, size // 2 + i],
                fill=(r, g, b, 255)
            )
        
        # Draw "P" letter
        try:
            font = ImageFont.truetype("arial.ttf", 36)
        except:
            font = ImageFont.load_default()
        
        draw.text((size // 2, size // 2), "P", fill="white", font=font, anchor="mm")
        
        logo_image = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
        logo_label = ctk.CTkLabel(parent, image=logo_image, text="")
        logo_label.pack()

    def _handle_login(self):
        """Process login attempt."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        # Validate inputs
        if not username or not password:
            self._show_error(t("login.error_empty"))
            return

        # Disable button during authentication
        self.login_btn.configure(state="disabled", text="⏳ ...")

        # Attempt login
        self.after(300, lambda: self._do_login(username, password))

    def _do_login(self, username, password):
        """Execute login logic."""
        user = AuthService.login(username, password)

        if user:
            self.error_label.configure(text="", text_color=COLORS["success"])
            self.login_btn.configure(
                text=f"✅  {t('login.welcome')}",
                fg_color=COLORS["success"]
            )
            self.after(500, lambda: self._login_success(user))
        else:
            self._show_error(t("login.error_invalid"))
            self.login_btn.configure(
                state="normal",
                text=f"🚀  {t('login.login_btn')}",
                fg_color=COLORS["primary"]
            )
            # Shake animation
            self._shake_animation()

    def _show_error(self, message):
        """Display error message with animation."""
        self.error_label.configure(text=f"⚠️  {message}", text_color=COLORS["danger"])

    def _shake_animation(self, count=0):
        """Shake the window for invalid login feedback."""
        if count < 6:
            offset = 8 if count % 2 == 0 else -8
            x = self.winfo_x() + offset
            y = self.winfo_y()
            self.geometry(f"+{x}+{y}")
            self.after(50, lambda: self._shake_animation(count + 1))
        else:
            # Reset position
            x = (self.winfo_screenwidth() - LOGIN_WINDOW_WIDTH) // 2
            y = (self.winfo_screenheight() - LOGIN_WINDOW_HEIGHT) // 2
            self.geometry(f"+{x}+{y}")

    def _login_success(self, user):
        """Handle successful login."""
        self.grab_release()
        self.destroy()
        self.on_login_success(user)

    def _change_language(self, lang_code):
        """Switch interface language."""
        i18n.set_language(lang_code)
        # Rebuild the login window
        self.grab_release()
        self.destroy()
        # Create new login window with updated language
        new_login = LoginWindow(self.master, self.on_login_success)

    def _on_close(self):
        """Handle window close button."""
        self.grab_release()
        self.master.destroy()
        sys.exit(0)

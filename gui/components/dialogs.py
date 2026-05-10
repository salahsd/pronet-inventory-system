# -*- coding: utf-8 -*-
"""
PRONET - Common Dialog Components
نوافذ حوار مشتركة (تأكيد، رسائل، إدخال)
"""

import customtkinter as ctk
from config import COLORS
from locales.i18n import t


class MessageDialog(ctk.CTkToplevel):
    """
    Modern message/confirmation dialog.
    Types: 'info', 'success', 'warning', 'error', 'confirm'
    """

    def __init__(self, master, title: str, message: str,
                 dialog_type: str = "info", on_confirm=None, on_cancel=None):
        super().__init__(master)
        self.result = False
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel

        # Type config
        type_config = {
            "info": {"icon": "ℹ️", "color": COLORS["info"], "btn_text": t("common.close")},
            "success": {"icon": "✅", "color": COLORS["success"], "btn_text": t("common.close")},
            "warning": {"icon": "⚠️", "color": COLORS["warning"], "btn_text": t("common.close")},
            "error": {"icon": "❌", "color": COLORS["danger"], "btn_text": t("common.close")},
            "confirm": {"icon": "❓", "color": COLORS["primary"], "btn_text": t("common.confirm")},
        }
        config = type_config.get(dialog_type, type_config["info"])

        # Window setup
        self.title(title)
        self.geometry("400x220")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center on parent
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 400) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 220) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        # ── Content ──
        card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="both", expand=True, padx=15, pady=15)

        # Icon
        icon_label = ctk.CTkLabel(
            card, text=config["icon"],
            font=ctk.CTkFont(size=40)
        )
        icon_label.pack(pady=(20, 10))

        # Message
        msg_label = ctk.CTkLabel(
            card, text=message,
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_primary"],
            wraplength=350
        )
        msg_label.pack(padx=20, pady=(0, 15))

        # ── Buttons ──
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 15))

        if dialog_type == "confirm":
            # Cancel button
            cancel_btn = ctk.CTkButton(
                btn_frame,
                text=f"✖  {t('common.cancel')}",
                fg_color="transparent",
                hover_color="#333",
                border_width=1,
                border_color=COLORS["border"],
                text_color=COLORS["text_secondary"],
                height=36,
                corner_radius=8,
                command=self._cancel
            )
            cancel_btn.pack(side="left", expand=True, padx=(0, 5), fill="x")

            # Confirm button
            confirm_btn = ctk.CTkButton(
                btn_frame,
                text=f"✔  {config['btn_text']}",
                fg_color=config["color"],
                hover_color=COLORS["primary_dark"],
                height=36,
                corner_radius=8,
                font=ctk.CTkFont(weight="bold"),
                command=self._confirm
            )
            confirm_btn.pack(side="right", expand=True, padx=(5, 0), fill="x")
        else:
            ok_btn = ctk.CTkButton(
                btn_frame,
                text=config["btn_text"],
                fg_color=config["color"],
                height=36,
                corner_radius=8,
                command=self._close
            )
            ok_btn.pack(expand=True, fill="x")

        # ESC to close
        self.bind("<Escape>", lambda e: self._cancel() if dialog_type == "confirm" else self._close())

    def _confirm(self):
        self.result = True
        if self.on_confirm:
            self.on_confirm()
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.result = False
        if self.on_cancel:
            self.on_cancel()
        self.grab_release()
        self.destroy()

    def _close(self):
        self.grab_release()
        self.destroy()


def show_message(master, title, message, dialog_type="info"):
    """Quick helper to show a message dialog."""
    dialog = MessageDialog(master, title, message, dialog_type)
    master.wait_window(dialog)
    return dialog.result


def show_confirm(master, title, message, on_confirm=None):
    """Quick helper to show a confirmation dialog."""
    dialog = MessageDialog(master, title, message, "confirm", on_confirm=on_confirm)
    master.wait_window(dialog)
    return dialog.result


class InputDialog(ctk.CTkToplevel):
    """Simple input dialog for getting text from user."""

    def __init__(self, master, title: str, label: str, default_value: str = ""):
        super().__init__(master)
        self.result = None

        self.title(title)
        self.geometry("380x200")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_dark"])

        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - 380) // 2
        y = master.winfo_rooty() + (master.winfo_height() - 200) // 2
        self.geometry(f"+{x}+{y}")

        self.transient(master)
        self.grab_set()

        card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="both", expand=True, padx=15, pady=15)

        lbl = ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=13),
                           text_color=COLORS["text_primary"])
        lbl.pack(pady=(20, 10), padx=20)

        self.entry = ctk.CTkEntry(
            card, height=38, font=ctk.CTkFont(size=13),
            fg_color="#0D1B2A", border_color=COLORS["border"], corner_radius=8
        )
        self.entry.pack(fill="x", padx=20)
        self.entry.insert(0, default_value)
        self.entry.focus()
        self.entry.bind("<Return>", lambda e: self._confirm())

        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(15, 15))

        ctk.CTkButton(
            btn_frame, text=t("common.cancel"),
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], height=34, corner_radius=8,
            command=self._cancel
        ).pack(side="left", expand=True, padx=(0, 5), fill="x")

        ctk.CTkButton(
            btn_frame, text=t("common.save"),
            fg_color=COLORS["primary"], height=34, corner_radius=8,
            font=ctk.CTkFont(weight="bold"), command=self._confirm
        ).pack(side="right", expand=True, padx=(5, 0), fill="x")

        self.bind("<Escape>", lambda e: self._cancel())

    def _confirm(self):
        self.result = self.entry.get().strip()
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()

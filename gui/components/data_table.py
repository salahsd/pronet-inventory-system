# -*- coding: utf-8 -*-
"""
PRONET - Reusable Data Table Component
جدول بيانات قابل لإعادة الاستخدام
"""

import customtkinter as ctk
from config import COLORS
from locales.i18n import t


class DataTable(ctk.CTkFrame):
    """
    A reusable data table component with:
    - Column headers with sorting
    - Alternating row colors
    - Row selection and hover effects
    - Scrollable content
    - Action buttons per row
    """

    def __init__(self, master, columns: list[dict], on_row_select=None,
                 show_actions=True, **kwargs):
        """
        Args:
            columns: List of column dicts with keys: 'key', 'title', 'width', 'anchor'
                     Example: [{'key': 'name', 'title': 'الاسم', 'width': 200, 'anchor': 'w'}]
            on_row_select: Callback when a row is clicked
            show_actions: Whether to show edit/delete action buttons
        """
        super().__init__(master, fg_color="transparent", **kwargs)
        self.columns = columns
        self.on_row_select = on_row_select
        self.show_actions = show_actions
        self.data = []
        self.selected_row = None
        self.row_frames = []
        self.on_edit = None
        self.on_delete = None
        self.on_pay = None

        self._create_widgets()

    def _create_widgets(self):
        """Build the table structure."""
        # ── Header Row ──
        self.header_frame = ctk.CTkFrame(
            self,
            fg_color=COLORS["primary_dark"],
            corner_radius=8,
            height=40
        )
        self.header_frame.pack(fill="x", pady=(0, 2))
        self.header_frame.pack_propagate(False)

        for col in self.columns:
            header_label = ctk.CTkLabel(
                self.header_frame,
                text=col.get('title', col['key']),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white",
                width=col.get('width', 100),
                anchor=col.get('anchor', 'center')
            )
            header_label.pack(side="left", padx=8, expand=col.get('expand', False), fill="x" if col.get('expand', False) else "none")

        if self.show_actions:
            actions_label = ctk.CTkLabel(
                self.header_frame,
                text=t("common.actions"),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white",
                width=100,
                anchor="center"
            )
            actions_label.pack(side="right", padx=8)

        # ── Body (Scrollable) ──
        self.body_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["primary"],
        )
        self.body_scroll.pack(fill="both", expand=True)

        # ── Empty State ──
        self.empty_label = ctk.CTkLabel(
            self.body_scroll,
            text=f"📭  {t('common.no_data')}",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )

    def set_data(self, data: list[dict]):
        """
        Populate the table with data.
        
        Args:
            data: List of dictionaries, each representing a row
        """
        self.data = data
        self._render_rows()

    def _render_rows(self):
        """Render all data rows."""
        # Clear existing rows
        for frame in self.row_frames:
            frame.destroy()
        self.row_frames.clear()

        if not self.data:
            self.empty_label.pack(pady=40)
            return
        else:
            self.empty_label.pack_forget()

        for idx, row_data in enumerate(self.data):
            is_alt = idx % 2 == 1
            bg_color = "#111b2e" if is_alt else COLORS["bg_card"]

            row_frame = ctk.CTkFrame(
                self.body_scroll,
                fg_color=bg_color,
                corner_radius=6,
                height=38
            )
            row_frame.pack(fill="x", pady=1, padx=2)
            row_frame.pack_propagate(False)

            # Bind click event
            row_frame.bind("<Button-1>", lambda e, d=row_data, f=row_frame: self._select_row(d, f))

            # Hover effects
            row_frame.bind("<Enter>", lambda e, f=row_frame: f.configure(fg_color=COLORS["primary_dark"]))
            row_frame.bind("<Leave>", lambda e, f=row_frame, bg=bg_color: f.configure(fg_color=bg_color))

            # Column values
            for col in self.columns:
                value = str(row_data.get(col['key'], ''))
                cell_label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=12),
                    text_color=COLORS["text_primary"],
                    width=col.get('width', 100),
                    anchor=col.get('anchor', 'center')
                )
                cell_label.pack(side="left", padx=8, expand=col.get('expand', False), fill="x" if col.get('expand', False) else "none")
                cell_label.bind("<Button-1>", lambda e, d=row_data, f=row_frame: self._select_row(d, f))

            # Action buttons
            if self.show_actions:
                actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent", width=100)
                actions_frame.pack(side="right", padx=5)

                edit_btn = ctk.CTkButton(
                    actions_frame,
                    text="✏️",
                    width=30,
                    height=28,
                    font=ctk.CTkFont(size=13),
                    fg_color=COLORS["info"],
                    hover_color=COLORS["primary"],
                    corner_radius=6,
                    command=lambda d=row_data: self._on_edit_click(d)
                )
                edit_btn.pack(side="left", padx=2)

                delete_btn = ctk.CTkButton(
                    actions_frame,
                    text="🗑️",
                    width=30,
                    height=28,
                    font=ctk.CTkFont(size=13),
                    fg_color=COLORS["danger"],
                    hover_color="#c62828",
                    corner_radius=6,
                    command=lambda d=row_data: self._on_delete_click(d)
                )
                delete_btn.pack(side="left", padx=2)

                # Optional Pay button (only if on_pay is set)
                if self.on_pay:
                    pay_btn = ctk.CTkButton(
                        actions_frame,
                        text="💰",
                        width=30,
                        height=28,
                        font=ctk.CTkFont(size=13),
                        fg_color="#28a745",
                        hover_color="#218838",
                        corner_radius=6,
                        command=lambda d=row_data: self._on_pay_click(d)
                    )
                    pay_btn.pack(side="left", padx=2)

            self.row_frames.append(row_frame)

    def _select_row(self, data, frame):
        """Handle row selection."""
        # Reset previous selection
        if self.selected_row:
            pass  # Could reset highlighting

        self.selected_row = data
        if self.on_row_select:
            self.on_row_select(data)

    def _on_edit_click(self, data):
        """Handle edit button click."""
        if self.on_edit:
            self.on_edit(data)

    def _on_delete_click(self, data):
        """Handle delete button click."""
        if self.on_delete:
            self.on_delete(data)

    def _on_pay_click(self, data):
        """Handle pay button click."""
        if self.on_pay:
            self.on_pay(data)

    def get_selected(self) -> dict | None:
        """Get currently selected row data."""
        return self.selected_row

    def refresh(self, new_data: list[dict] = None):
        """Refresh the table, optionally with new data."""
        if new_data is not None:
            self.data = new_data
        self._render_rows()

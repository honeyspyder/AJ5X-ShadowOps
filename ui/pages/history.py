"""
History of actions
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import load_history, clear_history


class HistoryPage(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        ctk.CTkLabel(
            header, text="HISTORY", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame, text="Refresh", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_frame, text="Clear All", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.NEON_RED, text_color=T.NEON_RED, command=self.clear,
        ).pack(side="left")

        # List
        self.list_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        self.list_card.grid(row=1, column=0, sticky="nsew")
        self.list_card.grid_columnconfigure(0, weight=1)
        self.list_card.grid_rowconfigure(0, weight=1)

        self.textbox = ctk.CTkTextbox(
            self.list_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.textbox.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)

        self.refresh()

    def refresh(self):
        history = load_history()
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")

        if not history:
            self.textbox.insert("1.0", "No history yet.\n\nActions like scans, pings, whois lookups will appear here.")
        else:
            lines = []
            for i, entry in enumerate(history, 1):
                ts = entry.get("timestamp", "—")
                typ = entry.get("type", "action").upper()
                summary = entry.get("summary", entry.get("target", "—"))
                lines.append(f"[{ts}]  {typ:<12}  {summary}")
            self.textbox.insert("1.0", "\n".join(lines))

        self.textbox.configure(state="disabled")

    def clear(self):
        clear_history()
        self.refresh()

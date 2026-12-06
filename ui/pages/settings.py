"""
Settings page - Themes and preferences
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core import theme as theme_module


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master, on_theme_change=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_theme_change = on_theme_change
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(
            header, text="SETTINGS", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        # Theme section
        theme_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        theme_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        theme_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            theme_card, text="THEME", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(18, 12))

        themes_frame = ctk.CTkFrame(theme_card, fg_color="transparent")
        themes_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        themes_frame.grid_columnconfigure((0, 1), weight=1)

        self.theme_var = ctk.StringVar(value=theme_module.get_current_theme_key())

        descriptions = {
            "cyber_green": "Default cyberpunk green neon",
            "blood_red": "Aggressive red / blood theme",
            "matrix": "Classic Matrix green on black",
            "cyber_blue": "Cool blue / purple cyber look",
        }

        for i, (key, data) in enumerate(theme_module.THEMES.items()):
            row, col = divmod(i, 2)
            frame = ctk.CTkFrame(themes_frame, fg_color=T.BG_SECONDARY, corner_radius=10)
            frame.grid(row=row, column=col, sticky="ew", padx=6, pady=6)

            rb = ctk.CTkRadioButton(
                frame, text=data["name"], variable=self.theme_var, value=key,
                font=get_font(13, "bold"), text_color=T.TEXT_PRIMARY,
                fg_color=data["NEON_PRIMARY"], hover_color=data["NEON_PRIMARY"],
                command=self._apply_theme,
            )
            rb.pack(anchor="w", padx=14, pady=(12, 2))

            ctk.CTkLabel(
                frame, text=descriptions.get(key, ""), font=get_font(11),
                text_color=T.TEXT_SECONDARY,
            ).pack(anchor="w", padx=14, pady=(0, 12))

        # About
        about_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        about_card.grid(row=2, column=0, sticky="ew")

        ctk.CTkLabel(
            about_card, text="ABOUT", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(18, 8))

        about_text = (
            "ShadowOps Console\n"
            "Version 1.0\n\n"
            "Professional cybersecurity toolkit\n\n"
            "Modules: Dashboard, Port Scanner, Subnet,\n"
            "DNS, WHOIS, Ping/Trace, Interfaces,\n"
            "Terminal, System, History, Settings\n\n"
            "Built with Python + CustomTkinter"
        )
        ctk.CTkLabel(
            about_card, text=about_text, font=get_font(12), text_color=T.TEXT_SECONDARY,
            justify="left",
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 20))

    def _apply_theme(self):
        key = self.theme_var.get()
        theme_module.set_theme(key)
        if self.on_theme_change:
            self.on_theme_change(key)

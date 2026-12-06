"""
Sidebar navigation for ShadowOps Console
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate, **kwargs):
        super().__init__(master, width=230, corner_radius=0, fg_color=T.BG_SECONDARY, **kwargs)
        self.on_navigate = on_navigate
        self.active_button = None
        self.buttons = {}

        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)

        # Logo
        self.logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.logo_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(22, 16))

        self.logo_label = ctk.CTkLabel(
            self.logo_frame, text="SHADOWOPS", font=get_mono_font(17, "bold"), text_color=T.NEON_GREEN,
        )
        self.logo_label.pack(anchor="w")

        self.subtitle = ctk.CTkLabel(
            self.logo_frame, text="CONSOLE  v1.0", font=get_mono_font(10), text_color=T.TEXT_SECONDARY,
        )
        self.subtitle.pack(anchor="w", pady=(2, 0))

        sep = ctk.CTkFrame(self, height=1, fg_color=T.BORDER_COLOR)
        sep.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))

        # Navigation
        self.nav_items = [
            ("dashboard", "Dashboard", "◉"),
            ("scanner", "Port Scanner", "⬡"),
            ("subnet", "Subnet Calc", "▣"),
            ("dns", "DNS Tools", "◎"),
            ("dnschanger", "DNS Changer", "⚡"),
            ("whois", "WHOIS", "◈"),
            ("network", "Ping / Trace", "↯"),
            ("interfaces", "Interfaces", "⬡"),
            ("netprofile", "Net Profile", "⌁"),
            ("listeners", "Listeners", "◎"),
            ("codec", "Codec Tools", "⌘"),
            ("terminal", "Terminal", ">_"),
            ("system", "System Info", "⚙"),
            ("history", "History", "☰"),
            ("settings", "Settings", "⚒"),
        ]

        self.nav_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", height=420)
        self.nav_frame.grid(row=2, column=0, sticky="nsew", padx=8)
        self.nav_frame.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        for i, (key, label, icon) in enumerate(self.nav_items):
            btn = ctk.CTkButton(
                self.nav_frame,
                text=f"  {icon}   {label}",
                font=get_font(12),
                fg_color="transparent",
                text_color=T.TEXT_SECONDARY,
                hover_color=T.BG_HOVER,
                anchor="w",
                height=38,
                corner_radius=8,
                command=lambda k=key: self._navigate(k),
            )
            btn.grid(row=i, column=0, sticky="ew", pady=2)
            self.buttons[key] = btn

        # Footer
        self.footer = ctk.CTkFrame(self, fg_color="transparent")
        self.footer.grid(row=3, column=0, sticky="ew", padx=16, pady=16)

        self.status_dot = ctk.CTkLabel(self.footer, text="●", font=get_font(11), text_color=T.NEON_GREEN)
        self.status_dot.pack(side="left")

        self.status_label = ctk.CTkLabel(
            self.footer, text="  System Ready", font=get_mono_font(10), text_color=T.TEXT_SECONDARY,
        )
        self.status_label.pack(side="left")

        # Do NOT navigate here — pages are not ready yet

    def _navigate(self, key: str):
        self.set_active(key)
        self.on_navigate(key)

    def set_active(self, key: str):
        if self.active_button is not None:
            try:
                self.active_button.configure(fg_color="transparent", text_color=T.TEXT_SECONDARY)
            except Exception:
                pass

        btn = self.buttons.get(key)
        if btn is not None:
            btn.configure(fg_color=T.BG_HOVER, text_color=T.NEON_GREEN)
            self.active_button = btn

    def set_status(self, text: str, color: str = None):
        if color is None:
            color = T.NEON_GREEN
        self.status_dot.configure(text_color=color)
        self.status_label.configure(text=f"  {text}")

    def refresh_colors(self):
        """Re-apply theme colors after theme switch."""
        self.configure(fg_color=T.BG_SECONDARY)
        self.logo_label.configure(text_color=T.NEON_GREEN)
        self.subtitle.configure(text_color=T.TEXT_SECONDARY)
        self.status_dot.configure(text_color=T.NEON_GREEN)
        self.status_label.configure(text_color=T.TEXT_SECONDARY)
        for key, btn in self.buttons.items():
            if btn is self.active_button:
                btn.configure(fg_color=T.BG_HOVER, text_color=T.NEON_GREEN, hover_color=T.BG_HOVER)
            else:
                btn.configure(fg_color="transparent", text_color=T.TEXT_SECONDARY, hover_color=T.BG_HOVER)


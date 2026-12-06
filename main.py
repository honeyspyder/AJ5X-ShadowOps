#!/usr/bin/env python3
"""
ShadowOps Console
Professional dark-themed cybersecurity toolkit
"""

import customtkinter as ctk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import theme as T
from ui.sidebar import Sidebar
from ui.pages.dashboard import DashboardPage
from ui.pages.scanner import ScannerPage
from ui.pages.subnet import SubnetPage
from ui.pages.dns_tools import DNSToolsPage
from ui.pages.dns_changer import DNSChangerPage
from ui.pages.system import SystemPage
from ui.pages.whois_page import WhoisPage
from ui.pages.network import NetworkPage
from ui.pages.terminal import TerminalPage
from ui.pages.history import HistoryPage
from ui.pages.settings import SettingsPage
from ui.pages.interfaces import InterfacesPage
from ui.pages.network_profile import NetworkProfilePage
from ui.pages.codec_tools import CodecToolsPage
from ui.pages.listeners import ListenersPage


class ShadowOpsApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ShadowOps Console")
        self.geometry("1150x750")
        self.minsize(1000, 680)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self.configure(fg_color=T.BG_DARK)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.pages = {}
        self.current_page = None

        self.content = ctk.CTkFrame(self, fg_color=T.BG_DARK, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self.show_page)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self._init_pages()
        self.show_page("dashboard")
        self.sidebar.set_active("dashboard")

        self.update_idletasks()
        self._center_window()

    def _center_window(self):
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _init_pages(self):
        status_cb = self.sidebar.set_status

        self.pages["dashboard"] = DashboardPage(self.content, on_navigate=self._nav_from_dashboard)
        self.pages["scanner"] = ScannerPage(self.content, set_status_callback=status_cb)
        self.pages["subnet"] = SubnetPage(self.content)
        self.pages["dns"] = DNSToolsPage(self.content, set_status_callback=status_cb)
        self.pages["dnschanger"] = DNSChangerPage(self.content, set_status_callback=status_cb)
        self.pages["whois"] = WhoisPage(self.content, set_status_callback=status_cb)
        self.pages["network"] = NetworkPage(self.content, set_status_callback=status_cb)
        self.pages["interfaces"] = InterfacesPage(self.content)
        self.pages["netprofile"] = NetworkProfilePage(self.content, set_status_callback=status_cb)
        self.pages["listeners"] = ListenersPage(self.content, set_status_callback=status_cb)
        self.pages["codec"] = CodecToolsPage(self.content, set_status_callback=status_cb)
        self.pages["terminal"] = TerminalPage(self.content, set_status_callback=status_cb)
        self.pages["system"] = SystemPage(self.content)
        self.pages["history"] = HistoryPage(self.content)
        self.pages["settings"] = SettingsPage(self.content, on_theme_change=self._on_theme_change)

        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
            page.grid_remove()

    def _nav_from_dashboard(self, key: str):
        self.show_page(key)
        self.sidebar.set_active(key)

    def show_page(self, key: str):
        if not self.pages:
            return

        if self.current_page is not None:
            self.current_page.grid_remove()

        page = self.pages.get(key)
        if page is not None:
            page.grid()
            self.current_page = page

            if key == "system" and hasattr(page, "refresh"):
                page.refresh()
            elif key == "dashboard" and hasattr(page, "refresh_stats"):
                page.refresh_stats()
            elif key == "history" and hasattr(page, "refresh"):
                page.refresh()

    def _on_theme_change(self, theme_key: str):
        from core import theme as theme_module
        theme_module.set_theme(theme_key)

        import core.theme as theme_ref
        self.configure(fg_color=theme_ref.BG_DARK)
        self.content.configure(fg_color=theme_ref.BG_DARK)

        current_key = None
        for k, p in self.pages.items():
            if p is self.current_page:
                current_key = k
            try:
                p.destroy()
            except Exception:
                pass

        self.pages = {}
        self.current_page = None
        self._init_pages()
        self.show_page(current_key or "dashboard")
        self.sidebar.set_active(current_key or "dashboard")
        self.sidebar.refresh_colors()
        self.sidebar.set_status(f"Theme: {theme_key}", theme_ref.NEON_CYAN)


def main():
    try:
        app = ShadowOpsApp()
        app.mainloop()
    except Exception as e:
        print(f"[CRITICAL] Application failed to start: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

"""
Wi-Fi / Network Profile Info
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import get_network_profile
import threading


class NetworkProfilePage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            header, text="NETWORK PROFILE", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkButton(
            header, text="Refresh", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh,
        ).pack(side="right")
        ctk.CTkButton(
            header, text="Copy All", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.copy_all,
        ).pack(side="right", padx=(0, 8))

        card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self.box = ctk.CTkTextbox(
            card, font=get_mono_font(13), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.box.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        self.box.insert("1.0", "Loading profile...")
        self.box.configure(state="disabled")
        self._last_text = ""

        self.refresh()

    def refresh(self):
        self.set_status("Loading network profile...", T.NEON_YELLOW)

        def _run():
            data = get_network_profile()
            self.after(0, lambda: self._show(data))

        threading.Thread(target=_run, daemon=True).start()

    def _show(self, data: dict):
        wifi = data.get("wifi") or {}
        dns = data.get("dns_servers") or []
        lines = [
            "NETWORK PROFILE",
            "=" * 48,
            f"Hostname     : {data.get('hostname', '—')}",
            f"OS           : {data.get('os', '—')}",
            f"Local IP     : {data.get('local_ip', '—')}",
            f"Public IP    : {data.get('public_ip', '—')}",
            f"Gateway      : {data.get('gateway', '—')}",
            f"DNS Servers  : {', '.join(dns) if dns else '—'}",
            "",
            "WI-FI",
            "-" * 48,
            f"SSID         : {wifi.get('ssid', '—')}",
            f"Signal       : {wifi.get('signal', '—')}",
            f"Radio        : {wifi.get('radio', '—')}",
            f"BSSID        : {wifi.get('bssid', '—')}",
            "",
            "INTERFACES",
            "-" * 48,
        ]
        for iface in data.get("interfaces") or []:
            status = "UP" if iface.get("isup") else "DOWN"
            lines.append(f"{iface.get('name', '?')}  [{status}]")
            for addr in iface.get("addresses") or []:
                extra = " (v6)" if addr.get("v6") else ""
                mask = addr.get("netmask") or ""
                lines.append(f"  └ {addr.get('ip', '—')}{extra}" + (f"  / {mask}" if mask else ""))
            lines.append("")

        text = "\n".join(lines).strip()
        self._last_text = text
        self.box.configure(state="normal")
        self.box.delete("1.0", "end")
        self.box.insert("1.0", text)
        self.box.configure(state="disabled")
        self.set_status("Profile loaded", T.NEON_GREEN)

    def copy_all(self):
        if not self._last_text:
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(self._last_text)
            self.set_status("Copied to clipboard", T.NEON_GREEN)
        except Exception:
            self.set_status("Copy failed", T.NEON_RED)

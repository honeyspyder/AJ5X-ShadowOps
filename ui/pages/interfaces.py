"""
Network Interfaces page
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import get_local_interfaces
import threading


class InterfacesPage(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkLabel(
            header, text="NETWORK INTERFACES", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        ctk.CTkButton(
            header, text="Refresh", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh,
        ).pack(side="right")

        self.container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.container.grid(row=1, column=0, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)

        self.refresh()

    def refresh(self):
        for w in self.container.winfo_children():
            w.destroy()

        def _load():
            ifaces = get_local_interfaces()
            self.after(0, lambda: self._render(ifaces))

        threading.Thread(target=_load, daemon=True).start()

    def _render(self, ifaces: list):
        if not ifaces:
            ctk.CTkLabel(
                self.container, text="No interfaces found.", font=get_font(13), text_color=T.TEXT_SECONDARY
            ).grid(row=0, column=0, pady=20)
            return

        for i, iface in enumerate(ifaces):
            card = ctk.CTkFrame(self.container, fg_color=T.BG_CARD, corner_radius=10)
            card.grid(row=i, column=0, sticky="ew", pady=6)
            card.grid_columnconfigure(1, weight=1)

            status_color = T.NEON_GREEN if iface.get("isup") else T.NEON_RED
            status_text = "UP" if iface.get("isup") else "DOWN"

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(12, 4))

            ctk.CTkLabel(
                top, text=iface["name"], font=get_mono_font(14, "bold"), text_color=T.TEXT_PRIMARY
            ).pack(side="left")

            ctk.CTkLabel(
                top, text=f"  ● {status_text}", font=get_mono_font(12), text_color=status_color
            ).pack(side="left")

            if iface.get("speed"):
                ctk.CTkLabel(
                    top, text=f"  {iface['speed']} Mbps", font=get_font(11), text_color=T.TEXT_MUTED
                ).pack(side="right")

            # Addresses
            addrs = iface.get("addresses", [])
            if not addrs:
                ctk.CTkLabel(
                    card, text="No IP addresses", font=get_font(12), text_color=T.TEXT_MUTED
                ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 12))
            else:
                for j, addr in enumerate(addrs):
                    ip = addr.get("ip", "—")
                    mask = addr.get("netmask", "")
                    v6 = " (IPv6)" if addr.get("v6") else ""
                    line = f"{ip}{v6}"
                    if mask:
                        line += f"  /  {mask}"
                    ctk.CTkLabel(
                        card, text=line, font=get_mono_font(12), text_color=T.TEXT_SECONDARY
                    ).grid(row=j + 1, column=0, sticky="w", padx=16, pady=(0, 4 if j < len(addrs)-1 else 12))

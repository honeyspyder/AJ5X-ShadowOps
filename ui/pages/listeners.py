"""
Local listening ports / services
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import get_listening_ports
import threading


class ListenersPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            header, text="LOCAL LISTENERS", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="  Ports open on this machine", font=get_font(12), text_color=T.TEXT_MUTED
        ).pack(side="left", pady=(6, 0))
        ctk.CTkButton(
            header, text="Refresh", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh,
        ).pack(side="right")

        card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        self.count_label = ctk.CTkLabel(
            card, text="", font=get_mono_font(12), text_color=T.TEXT_SECONDARY
        )
        self.count_label.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))

        self.box = ctk.CTkTextbox(
            card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8, wrap="none",
        )
        self.box.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.box.insert("1.0", "Loading listeners...")
        self.box.configure(state="disabled")

        self.refresh()

    def refresh(self):
        self.set_status("Scanning local listeners...", T.NEON_YELLOW)

        def _run():
            rows = get_listening_ports()
            self.after(0, lambda: self._show(rows))

        threading.Thread(target=_run, daemon=True).start()

    def _show(self, rows: list):
        lines = [f"{'PROTO':<6} {'ADDRESS':<24} {'PORT':<8} {'PID':<8} PROCESS", "-" * 72]
        for r in rows:
            if r.get("proto") == "ERR":
                lines.append(str(r.get("process")))
                continue
            addr = f"{r.get('ip', '')}:{r.get('port', '')}"
            lines.append(
                f"{r.get('proto', ''):<6} {addr:<24} {str(r.get('port', '')):<8} {str(r.get('pid', '')):<8} {r.get('process', '')}"
            )
        text = "\n".join(lines)
        self.box.configure(state="normal")
        self.box.delete("1.0", "end")
        self.box.insert("1.0", text)
        self.box.configure(state="disabled")
        self.count_label.configure(text=f"{len([x for x in rows if x.get('proto') != 'ERR'])} listening endpoints")
        self.set_status("Listeners updated", T.NEON_GREEN)

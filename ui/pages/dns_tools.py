"""
DNS Tools page
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import resolve_hostname, reverse_dns, is_valid_ip
import socket
import threading


class DNSToolsPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        title = ctk.CTkLabel(
            header,
            text="DNS TOOLS",
            font=get_mono_font(22, "bold"),
            text_color=T.TEXT_PRIMARY,
        )
        title.pack(side="left")

        # Input Card
        input_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        input_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        input_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            input_card,
            text="Hostname or IP Address",
            font=get_font(12),
            text_color=T.TEXT_SECONDARY,
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(18, 4))

        entry_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        entry_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.query_entry = ctk.CTkEntry(
            entry_frame,
            placeholder_text="e.g. google.com  or  8.8.8.8",
            height=40,
            font=get_mono_font(14),
            fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR,
            text_color=T.TEXT_PRIMARY,
        )
        self.query_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.query_entry.bind("<Return>", lambda e: self.lookup())

        lookup_btn = ctk.CTkButton(
            entry_frame,
            text="LOOKUP",
            width=110,
            height=40,
            font=get_mono_font(13, "bold"),
            fg_color=T.NEON_PURPLE,
            hover_color="#9333EA",
            text_color="#FFFFFF",
            command=self.lookup,
        )
        lookup_btn.grid(row=0, column=1)

        # Quick buttons
        quick = ctk.CTkFrame(input_card, fg_color="transparent")
        quick.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 18))

        for text, value in [("Google DNS", "8.8.8.8"), ("Cloudflare", "1.1.1.1"), ("Localhost", "127.0.0.1")]:
            btn = ctk.CTkButton(
                quick,
                text=text,
                width=100,
                height=30,
                font=get_font(11),
                fg_color=T.BG_SECONDARY,
                hover_color=T.BG_HOVER,
                border_width=1,
                border_color=T.BORDER_COLOR,
                text_color=T.TEXT_SECONDARY,
                command=lambda v=value: self._quick_fill(v),
            )
            btn.pack(side="left", padx=(0, 8))

        # Results
        results_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        results_card.grid(row=2, column=0, sticky="nsew")
        results_card.grid_columnconfigure(0, weight=1)
        results_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            results_card,
            text="RESULTS",
            font=get_mono_font(13, "bold"),
            text_color=T.NEON_CYAN,
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 8))

        self.results_box = ctk.CTkTextbox(
            results_card,
            font=get_mono_font(13),
            fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY,
            corner_radius=8,
        )
        self.results_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.results_box.insert("1.0", "Enter a hostname or IP and click LOOKUP.")
        self.results_box.configure(state="disabled")

    def _quick_fill(self, value: str):
        self.query_entry.delete(0, "end")
        self.query_entry.insert(0, value)

    def lookup(self):
        query = self.query_entry.get().strip()
        if not query:
            return

        self.set_status("Looking up...", T.NEON_YELLOW)
        self._clear_results()
        self._log(f"Query: {query}\n")

        def _run():
            lines = []
            try:
                if is_valid_ip(query):
                    # Reverse DNS
                    hostname = reverse_dns(query)
                    lines.append(f"Type          : Reverse DNS")
                    lines.append(f"IP Address    : {query}")
                    lines.append(f"Hostname      : {hostname or 'No PTR record found'}")
                else:
                    # Forward lookup
                    ip = resolve_hostname(query)
                    lines.append(f"Type          : Forward DNS")
                    lines.append(f"Hostname      : {query}")
                    lines.append(f"IP Address    : {ip or 'Resolution failed'}")

                    # Try to get more info
                    try:
                        infos = socket.getaddrinfo(query, None)
                        unique_ips = sorted({info[4][0] for info in infos})
                        if len(unique_ips) > 1:
                            lines.append(f"All IPs       : {', '.join(unique_ips)}")
                    except Exception:
                        pass

                # Extra: try getfqdn
                try:
                    fqdn = socket.getfqdn(query)
                    if fqdn and fqdn != query:
                        lines.append(f"FQDN          : {fqdn}")
                except Exception:
                    pass

            except Exception as e:
                lines.append(f"Error: {str(e)}")

            self.after(0, lambda: self._show_results(lines))

        threading.Thread(target=_run, daemon=True).start()

    def _clear_results(self):
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.configure(state="disabled")

    def _log(self, text: str):
        self.results_box.configure(state="normal")
        self.results_box.insert("end", text)
        self.results_box.configure(state="disabled")

    def _show_results(self, lines: list[str]):
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.insert("1.0", "\n".join(lines))
        self.results_box.configure(state="disabled")
        self.set_status("Lookup complete", T.NEON_GREEN)

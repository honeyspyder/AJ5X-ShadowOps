"""
WHOIS Lookup page
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import whois_lookup, save_history_entry
import threading


class WhoisPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(
            header, text="WHOIS LOOKUP", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        # Input
        input_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        input_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        input_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(input_card, text="Domain or IP", font=get_font(12), text_color=T.TEXT_SECONDARY).grid(
            row=0, column=0, sticky="w", padx=20, pady=(18, 4)
        )

        entry_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        entry_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 18))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.query_entry = ctk.CTkEntry(
            entry_frame, placeholder_text="e.g. example.com or 8.8.8.8",
            height=40, font=get_mono_font(14), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY,
        )
        self.query_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.query_entry.bind("<Return>", lambda e: self.lookup())

        self.lookup_btn = ctk.CTkButton(
            entry_frame, text="LOOKUP", width=110, height=40,
            font=get_mono_font(13, "bold"), fg_color=T.NEON_PURPLE,
            hover_color="#9333EA", text_color="#FFFFFF", command=self.lookup,
        )
        self.lookup_btn.grid(row=0, column=1)

        # Results
        results_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        results_card.grid(row=2, column=0, sticky="nsew")
        results_card.grid_columnconfigure(0, weight=1)
        results_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            results_card, text="RESULTS", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 8))

        self.results_box = ctk.CTkTextbox(
            results_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.results_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.results_box.insert("1.0", "Enter a domain or IP and click LOOKUP.")
        self.results_box.configure(state="disabled")

    def lookup(self):
        query = self.query_entry.get().strip()
        if not query:
            return

        self.lookup_btn.configure(state="disabled", text="...")
        self.set_status("WHOIS lookup...", T.NEON_YELLOW)
        self._set_text("Looking up, please wait...\n")

        def _run():
            result = whois_lookup(query)
            self.after(0, lambda: self._show(result, query))

        threading.Thread(target=_run, daemon=True).start()

    def _set_text(self, text: str):
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.insert("1.0", text)
        self.results_box.configure(state="disabled")

    def _show(self, result: dict, query: str):
        self.lookup_btn.configure(state="normal", text="LOOKUP")
        if not result.get("success"):
            self._set_text(f"Error: {result.get('data', 'Unknown error')}")
            self.set_status("WHOIS failed", T.NEON_RED)
            return

        data = result["data"]
        lines = [f"Query: {query}", "=" * 50, ""]
        for key, value in data.items():
            if isinstance(value, list):
                value = ", ".join(str(v) for v in value)
            lines.append(f"{key.replace('_', ' ').title():<22}: {value}")

        self._set_text("\n".join(lines))
        self.set_status("WHOIS complete", T.NEON_GREEN)

        try:
            save_history_entry({
                "type": "whois",
                "target": query,
                "summary": f"WHOIS for {query}",
            })
        except Exception:
            pass

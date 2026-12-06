"""
Network Tools: Ping + Traceroute
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import ping_host, traceroute_host, save_history_entry, is_valid_ip, resolve_hostname
import threading


class NetworkPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._running = False

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(
            header, text="NETWORK TOOLS", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        # Input
        input_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        input_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        input_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(input_card, text="Target Host", font=get_font(12), text_color=T.TEXT_SECONDARY).grid(
            row=0, column=0, sticky="w", padx=20, pady=(18, 4)
        )

        entry_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        entry_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.target_entry = ctk.CTkEntry(
            entry_frame, placeholder_text="e.g. 8.8.8.8 or google.com",
            height=40, font=get_mono_font(14), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY,
        )
        self.target_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))

        btn_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 18))

        self.ping_btn = ctk.CTkButton(
            btn_frame, text="PING", width=100, height=38,
            font=get_mono_font(13, "bold"), fg_color=T.NEON_GREEN,
            hover_color="#00CC7A", text_color="#0A0A0F", command=self.do_ping,
        )
        self.ping_btn.pack(side="left", padx=(0, 10))

        self.trace_btn = ctk.CTkButton(
            btn_frame, text="TRACEROUTE", width=130, height=38,
            font=get_mono_font(13, "bold"), fg_color=T.NEON_CYAN,
            hover_color="#00B8E0", text_color="#0A0A0F", command=self.do_traceroute,
        )
        self.trace_btn.pack(side="left")

        # Results
        results_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        results_card.grid(row=2, column=0, sticky="nsew")
        results_card.grid_columnconfigure(0, weight=1)
        results_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            results_card, text="OUTPUT", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 8))

        self.output_box = ctk.CTkTextbox(
            results_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.output_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.output_box.insert("1.0", "Ready. Enter a target and choose Ping or Traceroute.")
        self.output_box.configure(state="disabled")

    def _set_output(self, text: str):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", text)
        self.output_box.configure(state="disabled")

    def _set_running(self, running: bool):
        self._running = running
        state = "disabled" if running else "normal"
        self.ping_btn.configure(state=state)
        self.trace_btn.configure(state=state)

    def do_ping(self):
        if self._running:
            return
        target = self.target_entry.get().strip()
        if not target:
            return

        self._set_running(True)
        self.set_status("Pinging...", T.NEON_YELLOW)
        self._set_output(f"Pinging {target} ...\n")

        def _run():
            result = ping_host(target, count=4)
            self.after(0, lambda: self._finish_ping(result))

        threading.Thread(target=_run, daemon=True).start()

    def _finish_ping(self, result: dict):
        self._set_running(False)
        status = "T.SUCCESS" if result["success"] else "FAILED"
        text = f"=== PING {result['host']} ===\nStatus: {status}\n\n{result['output']}"
        self._set_output(text)
        self.set_status("Ping complete", T.NEON_GREEN if result["success"] else T.NEON_RED)
        try:
            save_history_entry({"type": "ping", "target": result["host"], "summary": f"Ping {result['host']} → {status}"})
        except Exception:
            pass

    def do_traceroute(self):
        if self._running:
            return
        target = self.target_entry.get().strip()
        if not target:
            return

        self._set_running(True)
        self.set_status("Tracing route...", T.NEON_YELLOW)
        self._set_output(f"Tracing route to {target} ...\nThis may take a while.\n")

        def _run():
            result = traceroute_host(target)
            self.after(0, lambda: self._finish_trace(result))

        threading.Thread(target=_run, daemon=True).start()

    def _finish_trace(self, result: dict):
        self._set_running(False)
        status = "T.SUCCESS" if result["success"] else "FAILED / PARTIAL"
        text = f"=== TRACEROUTE {result['host']} ===\nStatus: {status}\n\n{result['output']}"
        self._set_output(text)
        self.set_status("Traceroute complete", T.NEON_GREEN if result["success"] else T.NEON_YELLOW)
        try:
            save_history_entry({"type": "traceroute", "target": result["host"], "summary": f"Traceroute {result['host']}"})
        except Exception:
            pass

"""
Embedded Terminal (safe command runner)
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import run_command
import threading


class TerminalPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.history = []
        self.history_index = -1

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            header, text="TERMINAL", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="  (safe mode — dangerous commands blocked)",
            font=get_font(11), text_color=T.TEXT_MUTED
        ).pack(side="left")

        # Output
        self.output = ctk.CTkTextbox(
            self, font=get_mono_font(12), fg_color=T.BG_CARD,
            text_color=T.NEON_GREEN, corner_radius=10,
        )
        self.output.grid(row=1, column=0, sticky="nsew", pady=(0, 12))
        self.output.insert("1.0", "ShadowOps Terminal v1.0\nType a command and press Enter.\n\n")
        self.output.configure(state="disabled")

        # Input line
        input_frame = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=10, height=50)
        input_frame.grid(row=2, column=0, sticky="ew")
        input_frame.grid_columnconfigure(1, weight=1)
        input_frame.grid_propagate(False)

        ctk.CTkLabel(
            input_frame, text=" ▸ ", font=get_mono_font(16, "bold"), text_color=T.NEON_GREEN
        ).grid(row=0, column=0, padx=(12, 0), pady=10)

        self.cmd_entry = ctk.CTkEntry(
            input_frame, placeholder_text="command...",
            height=36, font=get_mono_font(13), fg_color=T.BG_SECONDARY,
            border_width=0, text_color=T.TEXT_PRIMARY,
        )
        self.cmd_entry.grid(row=0, column=1, sticky="ew", padx=8, pady=8)
        self.cmd_entry.bind("<Return>", lambda e: self.execute())
        self.cmd_entry.bind("<Up>", self._history_up)
        self.cmd_entry.bind("<Down>", self._history_down)

        run_btn = ctk.CTkButton(
            input_frame, text="RUN", width=70, height=32,
            font=get_mono_font(12, "bold"), fg_color=T.NEON_GREEN,
            hover_color="#00CC7A", text_color="#0A0A0F", command=self.execute,
        )
        run_btn.grid(row=0, column=2, padx=(0, 12), pady=8)

    def _append(self, text: str, color=None):
        self.output.configure(state="normal")
        self.output.insert("end", text)
        self.output.see("end")
        self.output.configure(state="disabled")

    def execute(self):
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return

        self.history.append(cmd)
        self.history_index = len(self.history)
        self.cmd_entry.delete(0, "end")

        self._append(f"\n▸ {cmd}\n")
        self.set_status(f"Running: {cmd[:30]}...", T.NEON_YELLOW)

        def _run():
            result = run_command(cmd)
            self.after(0, lambda: self._finish(result))

        threading.Thread(target=_run, daemon=True).start()

    def _finish(self, result: dict):
        self._append(result["output"] + "\n")
        if result["success"]:
            self.set_status("Command finished", T.NEON_GREEN)
        else:
            self.set_status("Command failed / blocked", T.NEON_RED)

    def _history_up(self, event):
        if not self.history:
            return
        self.history_index = max(0, self.history_index - 1)
        self.cmd_entry.delete(0, "end")
        self.cmd_entry.insert(0, self.history[self.history_index])

    def _history_down(self, event):
        if not self.history:
            return
        self.history_index = min(len(self.history), self.history_index + 1)
        self.cmd_entry.delete(0, "end")
        if self.history_index < len(self.history):
            self.cmd_entry.insert(0, self.history[self.history_index])

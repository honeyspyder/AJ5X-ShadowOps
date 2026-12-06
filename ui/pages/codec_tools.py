"""
Base64 / URL / JWT tools
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import b64_encode, b64_decode, url_encode, url_decode, jwt_decode
import json


class CodecToolsPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            header, text="CODEC TOOLS", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="  Base64 · URL · JWT", font=get_font(12), text_color=T.TEXT_MUTED
        ).pack(side="left", pady=(6, 0))

        # Input
        in_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        in_card.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        in_card.grid_columnconfigure(0, weight=1)
        in_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            in_card, text="INPUT", font=get_mono_font(12, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 4))

        self.input_box = ctk.CTkTextbox(
            in_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8, height=120,
        )
        self.input_box.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 10))

        # Buttons
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        for text, cmd in [
            ("Base64 Encode", self.do_b64_enc),
            ("Base64 Decode", self.do_b64_dec),
            ("URL Encode", self.do_url_enc),
            ("URL Decode", self.do_url_dec),
            ("JWT Decode", self.do_jwt),
            ("Clear", self.clear),
        ]:
            ctk.CTkButton(
                btns, text=text, height=34, font=get_font(11),
                fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
                border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY, command=cmd,
            ).pack(side="left", padx=(0, 6))

        # Output
        out_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        out_card.grid(row=3, column=0, sticky="nsew")
        out_card.grid_columnconfigure(0, weight=1)
        out_card.grid_rowconfigure(1, weight=1)

        row = ctk.CTkFrame(out_card, fg_color="transparent")
        row.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            row, text="OUTPUT", font=get_mono_font(12, "bold"), text_color=T.NEON_CYAN
        ).pack(side="left")
        ctk.CTkButton(
            row, text="Copy", width=70, height=28, font=get_font(11),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.copy_out,
        ).pack(side="right")

        self.output_box = ctk.CTkTextbox(
            out_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.output_box.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))

    def _input(self) -> str:
        return self.input_box.get("1.0", "end").strip()

    def _set_out(self, text: str):
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", text)

    def do_b64_enc(self):
        try:
            self._set_out(b64_encode(self._input()))
            self.set_status("Base64 encoded", T.NEON_GREEN)
        except Exception as e:
            self._set_out(f"Error: {e}")
            self.set_status("Encode failed", T.NEON_RED)

    def do_b64_dec(self):
        try:
            self._set_out(b64_decode(self._input()))
            self.set_status("Base64 decoded", T.NEON_GREEN)
        except Exception as e:
            self._set_out(f"Error: {e}")
            self.set_status("Decode failed", T.NEON_RED)

    def do_url_enc(self):
        try:
            self._set_out(url_encode(self._input()))
            self.set_status("URL encoded", T.NEON_GREEN)
        except Exception as e:
            self._set_out(f"Error: {e}")

    def do_url_dec(self):
        try:
            self._set_out(url_decode(self._input()))
            self.set_status("URL decoded", T.NEON_GREEN)
        except Exception as e:
            self._set_out(f"Error: {e}")

    def do_jwt(self):
        result = jwt_decode(self._input())
        if not result.get("ok"):
            self._set_out(f"Error: {result.get('error')}")
            self.set_status("JWT decode failed", T.NEON_RED)
            return
        text = (
            "=== HEADER ===\n"
            + json.dumps(result["header"], indent=2, ensure_ascii=False)
            + "\n\n=== PAYLOAD ===\n"
            + json.dumps(result["payload"], indent=2, ensure_ascii=False)
            + "\n\n=== SIGNATURE ===\n"
            + (result.get("signature") or "—")
            + "\n\nNote: Signature is NOT verified."
        )
        self._set_out(text)
        self.set_status("JWT decoded", T.NEON_GREEN)

    def clear(self):
        self.input_box.delete("1.0", "end")
        self.output_box.delete("1.0", "end")

    def copy_out(self):
        text = self.output_box.get("1.0", "end").strip()
        if not text:
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.set_status("Copied", T.NEON_GREEN)
        except Exception:
            self.set_status("Copy failed", T.NEON_RED)

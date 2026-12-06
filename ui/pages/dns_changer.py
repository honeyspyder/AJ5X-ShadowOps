"""
DNS Changer page - Windows DNS presets and custom
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import (
    DNS_PRESETS, load_last_dns, apply_dns_all_interfaces, reset_dns_all_interfaces,
    get_connected_interfaces_windows, show_dns_windows, flush_dns_windows, ping_host,
    dns_speed_test,
)
import threading
import platform


class DNSChangerPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._busy = False

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            header, text="DNS CHANGER", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        if platform.system().lower() != "windows":
            ctk.CTkLabel(
                header, text="  (Windows only)", font=get_font(12), text_color=T.NEON_YELLOW
            ).pack(side="left", pady=(6, 0))

        # Last used + presets card
        top = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        top.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        top.grid_columnconfigure(0, weight=1)

        last = load_last_dns()
        last_name = last.get("name") or "None"
        last_dns = f"{last.get('dns1', '')} / {last.get('dns2', '')}".strip(" /")
        self.last_label = ctk.CTkLabel(
            top,
            text=f"Last Used:  {last_name}" + (f"  ({last_dns})" if last_dns else ""),
            font=get_mono_font(12),
            text_color=T.TEXT_SECONDARY,
        )
        self.last_label.grid(row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            top, text="PRESETS", font=get_mono_font(12, "bold"), text_color=T.NEON_CYAN
        ).grid(row=1, column=0, sticky="w", padx=16, pady=(4, 6))

        presets_frame = ctk.CTkFrame(top, fg_color="transparent")
        presets_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))
        presets_frame.grid_columnconfigure((0, 1, 2), weight=1)

        for i, (name, (d1, d2)) in enumerate(DNS_PRESETS.items()):
            r, c = divmod(i, 3)
            btn = ctk.CTkButton(
                presets_frame,
                text=f"{name}\n{d1}",
                height=52,
                font=get_font(11),
                fg_color=T.BG_SECONDARY,
                hover_color=T.BG_HOVER,
                border_width=1,
                border_color=T.BORDER_COLOR,
                text_color=T.TEXT_PRIMARY,
                command=lambda n=name, a=d1, b=d2: self.apply_preset(n, a, b),
            )
            btn.grid(row=r, column=c, sticky="ew", padx=4, pady=4)

        # Custom + actions
        custom = ctk.CTkFrame(top, fg_color="transparent")
        custom.grid(row=3, column=0, sticky="ew", padx=16, pady=(8, 8))
        custom.grid_columnconfigure((0, 1), weight=1)

        self.dns1_entry = ctk.CTkEntry(
            custom, placeholder_text="Primary DNS", height=36,
            font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY,
        )
        self.dns1_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.dns2_entry = ctk.CTkEntry(
            custom, placeholder_text="Secondary DNS", height=36,
            font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY,
        )
        self.dns2_entry.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        actions = ctk.CTkFrame(top, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", padx=16, pady=(4, 14))

        self.apply_btn = ctk.CTkButton(
            actions, text="Apply Custom", width=120, height=34,
            font=get_mono_font(12, "bold"), fg_color=T.NEON_GREEN,
            hover_color="#00CC7A", text_color="#0A0A0F", command=self.apply_custom,
        )
        self.apply_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Apply Last", width=100, height=34, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY, command=self.apply_last,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Reset DHCP", width=100, height=34, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.NEON_RED, text_color=T.NEON_RED, command=self.reset_dns,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Show DNS", width=90, height=34, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.show_dns,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Flush DNS", width=90, height=34, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.flush_dns,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Speed Test", width=100, height=34, font=get_mono_font(12, "bold"),
            fg_color=T.NEON_CYAN, hover_color="#00B8E0", text_color="#0A0A0F",
            command=self.speed_test,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions, text="Apply Best", width=100, height=34, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.NEON_GREEN, text_color=T.NEON_GREEN, command=self.apply_best,
        ).pack(side="left")

        # Output
        out_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        out_card.grid(row=2, column=0, sticky="nsew")
        out_card.grid_columnconfigure(0, weight=1)
        out_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            out_card, text="OUTPUT", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 6))

        self.output = ctk.CTkTextbox(
            out_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8,
        )
        self.output.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 14))
        self.output.insert(
            "1.0",
            "DNS Changer ready.\n\n"
            "Note: Changing DNS requires Administrator privileges on Windows.\n"
            "Run ShadowOps as Administrator for apply/reset to work.\n\n"
            "Presets include Google, Cloudflare, Shecan, 403, Radar Game, AdGuard, Quad9.",
        )
        self.output.configure(state="disabled")

    def _log(self, text: str):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _set_busy(self, busy: bool):
        self._busy = busy
        state = "disabled" if busy else "normal"
        self.apply_btn.configure(state=state)

    def apply_preset(self, name: str, dns1: str, dns2: str):
        if self._busy:
            return
        self._set_busy(True)
        self.set_status(f"Applying {name}...", T.NEON_YELLOW)
        self._log(f"Applying {name}\nPrimary: {dns1}\nSecondary: {dns2}\n\nPlease wait...")

        def _run():
            result = apply_dns_all_interfaces(dns1, dns2, name)
            # optional ping
            ping = ping_host("google.com", count=2)
            self.after(0, lambda: self._done_apply(name, dns1, dns2, result, ping))

        threading.Thread(target=_run, daemon=True).start()

    def apply_custom(self):
        dns1 = self.dns1_entry.get().strip()
        dns2 = self.dns2_entry.get().strip() or None
        if not dns1:
            self._log("Enter Primary DNS.")
            return
        self.apply_preset("Custom DNS", dns1, dns2 or "")

    def apply_last(self):
        last = load_last_dns()
        if not last.get("dns1"):
            self._log("No last used DNS saved.")
            return
        self.apply_preset(last.get("name", "Last DNS"), last["dns1"], last.get("dns2") or "")

    def reset_dns(self):
        if self._busy:
            return
        self._set_busy(True)
        self.set_status("Resetting DNS...", T.NEON_YELLOW)
        self._log("Resetting all interfaces to Automatic (DHCP)...")

        def _run():
            result = reset_dns_all_interfaces()
            self.after(0, lambda: self._done_reset(result))

        threading.Thread(target=_run, daemon=True).start()

    def show_dns(self):
        self.set_status("Reading DNS...", T.NEON_YELLOW)

        def _run():
            ifaces = get_connected_interfaces_windows()
            if not ifaces:
                ifaces = ["Wi-Fi", "Ethernet"]
            lines = ["Current DNS Settings", "=" * 40, ""]
            for iface in ifaces:
                lines.append(f"Interface: {iface}")
                lines.append(show_dns_windows(iface))
                lines.append("")
            self.after(0, lambda: self._log("\n".join(lines)))
            self.after(0, lambda: self.set_status("DNS info loaded", T.NEON_GREEN))

        threading.Thread(target=_run, daemon=True).start()

    def flush_dns(self):
        def _run():
            res = flush_dns_windows()
            self.after(0, lambda: self._log(res.get("output", "Done")))
            self.after(0, lambda: self.set_status("DNS cache flushed", T.NEON_GREEN if res.get("success") else T.NEON_RED))

        threading.Thread(target=_run, daemon=True).start()

    def _done_apply(self, name, dns1, dns2, result, ping):
        self._set_busy(False)
        lines = [
            f"Applied: {name}",
            f"Primary: {dns1}",
            f"Secondary: {dns2 or '—'}",
            f"Success on {result.get('ok_count', 0)} interface(s)",
            "",
            result.get("output", ""),
            "",
            "Ping test (google.com):",
            ping.get("output", "")[:800],
        ]
        self._log("\n".join(lines))
        if result.get("success"):
            self.set_status(f"DNS → {name}", T.NEON_GREEN)
            last = load_last_dns()
            last_dns = f"{last.get('dns1', '')} / {last.get('dns2', '')}".strip(" /")
            self.last_label.configure(
                text=f"Last Used:  {last.get('name', name)}" + (f"  ({last_dns})" if last_dns else "")
            )
        else:
            self.set_status("DNS change failed", T.NEON_RED)

    def _done_reset(self, result):
        self._set_busy(False)
        self._log(
            f"Reset to DHCP\nSuccess on {result.get('ok_count', 0)} interface(s)\n\n"
            + result.get("output", "")
        )
        self.set_status(
            "DNS reset" if result.get("success") else "Reset failed",
            T.NEON_GREEN if result.get("success") else T.NEON_RED,
        )

    def speed_test(self):
        if self._busy:
            return
        self._set_busy(True)
        self.set_status("DNS speed test running...", T.NEON_YELLOW)
        self._log("Testing preset DNS servers against google.com ...\nPlease wait...")

        def _run():
            results = dns_speed_test(hostname="google.com")
            self.after(0, lambda: self._show_speed(results))

        threading.Thread(target=_run, daemon=True).start()

    def _show_speed(self, results: list):
        self._set_busy(False)
        lines = ["DNS SPEED TEST", "=" * 50, f"{'SERVER':<18} {'MS':>8}  STATUS", "-" * 50]
        best = None
        for r in results:
            ms = f"{r['ms']:.1f}" if r.get("ms") is not None else "—"
            status = "OK" if r.get("ok") else r.get("error", "FAIL")
            ans = (", ".join(r.get("answers") or [])[:40]) if r.get("ok") else ""
            lines.append(f"{r.get('server', ''):<18} {ms:>8}  {status}  {ans}")
            if r.get("ok") and best is None:
                best = r
        lines.append("")
        if best:
            # find preset name for this server
            name = "SpeedTest Best"
            pair2 = ""
            for n, (a, b) in DNS_PRESETS.items():
                if best["server"] in (a, b):
                    name = n
                    pair2 = b if best["server"] == a else a
                    break
            lines.append(f"Best: {best['server']} ({best['ms']} ms)")
            lines.append("Click a preset to apply, or use Apply Best below.")
            self._best = (name, best["server"], pair2)
            # offer apply best via stored state - add button dynamically not needed, use method
        else:
            self._best = None
            lines.append("No successful DNS responses.")
        self._log("\n".join(lines))
        self.set_status("Speed test done", T.NEON_GREEN)

        # If best exists, auto-show tip in status
        if getattr(self, "_best", None):
            self.set_status(f"Best DNS: {self._best[1]} — use preset or Apply Best", T.NEON_CYAN)

    def apply_best(self):
        best = getattr(self, "_best", None)
        if not best:
            self._log("Run Speed Test first to find the best DNS.")
            return
        name, dns1, dns2 = best
        self.apply_preset(name, dns1, dns2 or "")

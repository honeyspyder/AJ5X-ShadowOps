"""
Port Scanner page - Professional multi-threaded scanner with progress
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import scan_port, is_valid_ip, resolve_hostname, COMMON_PORTS, save_history_entry
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from datetime import datetime


class ScannerPage(ctk.CTkFrame):
    def __init__(self, master, set_status_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.set_status = set_status_callback or (lambda *a, **k: None)
        self.is_scanning = False
        self._stop_flag = False
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkLabel(
            header, text="PORT SCANNER", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="  Multi-threaded", font=get_font(11), text_color=T.TEXT_MUTED
        ).pack(side="left", pady=(6, 0))

        input_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        input_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        input_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            input_card, text="Target", font=get_font(12), text_color=T.TEXT_SECONDARY
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 4))

        self.target_entry = ctk.CTkEntry(
            input_card,
            placeholder_text="IP address or hostname  (e.g. 192.168.1.1  or  scanme.nmap.org)",
            height=38, font=get_mono_font(13), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY,
        )
        self.target_entry.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        ports_row = ctk.CTkFrame(input_card, fg_color="transparent")
        ports_row.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        ports_row.grid_columnconfigure(1, weight=1)

        self.port_mode = ctk.CTkSegmentedButton(
            ports_row,
            values=["Common", "1-1024", "1-65535", "Custom"],
            font=get_font(12),
            selected_color=T.NEON_GREEN,
            selected_hover_color="#00CC7A",
            unselected_color=T.BG_SECONDARY,
            unselected_hover_color=T.BG_HOVER,
            text_color=T.TEXT_PRIMARY,
            command=self._on_port_mode_change,
        )
        self.port_mode.set("Common")
        self.port_mode.grid(row=0, column=0, sticky="w")

        self.custom_ports_entry = ctk.CTkEntry(
            ports_row,
            placeholder_text="22,80,443,8000-8100",
            height=34, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY, state="disabled",
        )
        self.custom_ports_entry.grid(row=0, column=1, sticky="ew", padx=(12, 0))

        btn_row = ctk.CTkFrame(input_card, fg_color="transparent")
        btn_row.grid(row=3, column=0, sticky="ew", padx=20, pady=(4, 8))

        self.scan_btn = ctk.CTkButton(
            btn_row, text="START SCAN", width=130, height=38,
            font=get_mono_font(13, "bold"), fg_color=T.NEON_GREEN,
            hover_color="#00CC7A", text_color="#0A0A0F", command=self.start_scan,
        )
        self.scan_btn.pack(side="left")

        self.stop_btn = ctk.CTkButton(
            btn_row, text="STOP", width=80, height=38, font=get_font(12),
            fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.NEON_RED, text_color=T.NEON_RED, state="disabled",
            command=self.stop_scan,
        )
        self.stop_btn.pack(side="left", padx=(10, 0))

        self.progress_label = ctk.CTkLabel(
            btn_row, text="", font=get_mono_font(12), text_color=T.TEXT_SECONDARY
        )
        self.progress_label.pack(side="left", padx=(18, 0))

        self.progress = ctk.CTkProgressBar(
            input_card, height=8, progress_color=T.NEON_GREEN, fg_color=T.BG_SECONDARY
        )
        self.progress.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 16))
        self.progress.set(0)

        results_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        results_card.grid(row=3, column=0, sticky="nsew")
        results_card.grid_columnconfigure(0, weight=1)
        results_card.grid_rowconfigure(1, weight=1)

        results_header = ctk.CTkFrame(results_card, fg_color="transparent")
        results_header.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))

        ctk.CTkLabel(
            results_header, text="SCAN RESULTS", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).pack(side="left")

        self.result_count = ctk.CTkLabel(
            results_header, text="", font=get_mono_font(12), text_color=T.TEXT_SECONDARY
        )
        self.result_count.pack(side="right")

        self.results_box = ctk.CTkTextbox(
            results_card, font=get_mono_font(12), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8, wrap="none",
        )
        self.results_box.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 14))
        self.results_box.insert("1.0", "Ready to scan.\n\nEnter a target and click START SCAN.")
        self.results_box.configure(state="disabled")

    def _on_port_mode_change(self, value):
        if value == "Custom":
            self.custom_ports_entry.configure(state="normal")
        else:
            self.custom_ports_entry.configure(state="disabled")

    def _get_ports(self) -> list[int]:
        mode = self.port_mode.get()
        if mode == "Common":
            return list(COMMON_PORTS.keys())
        elif mode == "1-1024":
            return list(range(1, 1025))
        elif mode == "1-65535":
            return list(range(1, 65536))
        else:
            raw = self.custom_ports_entry.get().strip()
            ports = set()
            for part in raw.split(","):
                part = part.strip()
                if not part:
                    continue
                if "-" in part:
                    try:
                        start, end = map(int, part.split("-", 1))
                        ports.update(range(max(1, start), min(65535, end) + 1))
                    except ValueError:
                        continue
                else:
                    try:
                        p = int(part)
                        if 1 <= p <= 65535:
                            ports.add(p)
                    except ValueError:
                        continue
            return sorted(ports)

    def start_scan(self):
        if self.is_scanning:
            return

        target = self.target_entry.get().strip()
        if not target:
            self._log("Error: Please enter a target IP or hostname.")
            return

        ip = target
        if not is_valid_ip(target):
            resolved = resolve_hostname(target)
            if not resolved:
                self._log(f"Error: Could not resolve hostname '{target}'")
                return
            ip = resolved
            self._log(f"Resolved {target} → {ip}")

        ports = self._get_ports()
        if not ports:
            self._log("Error: No valid ports specified.")
            return

        if len(ports) > 10000:
            self._log(f"[!] Warning: Scanning {len(ports)} ports will take a long time.")

        self.is_scanning = True
        self._stop_flag = False
        self.scan_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.set_status("Scanning...", T.NEON_YELLOW)
        self.progress.set(0)
        self.progress_label.configure(text=f"0 / {len(ports)}")
        self.result_count.configure(text="")

        self._log(f"\n{'='*54}")
        self._log(f"Scan started  {datetime.now().strftime('%H:%M:%S')}")
        self._log(f"Target: {ip}   Ports: {len(ports)}")
        self._log(f"{'='*54}\n")

        def _run():
            open_ports = []
            total = len(ports)
            done = 0
            # Adaptive workers: more for large scans, avoid oversubscription
            if total > 10000:
                max_workers = 150
            elif total > 1000:
                max_workers = 100
            else:
                max_workers = 50

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_map = {
                    executor.submit(scan_port, ip, port, 1.2): port for port in ports
                }
                for future in as_completed(future_map):
                    if self._stop_flag:
                        for f in future_map:
                            f.cancel()
                        break

                    port = future_map[future]
                    done += 1
                    try:
                        is_open = future.result()
                    except Exception:
                        is_open = False

                    if is_open:
                        service = COMMON_PORTS.get(port, "Unknown")
                        open_ports.append((port, service))
                        self.after(0, lambda p=port, s=service: self._log(f"[OPEN]  {p:<6}  {s}"))

                    # Update UI less often for better performance
                    step = max(20, total // 50)
                    if done % step == 0 or done == total:
                        pct = done / total
                        self.after(0, lambda d=done, t=total, p=pct: self._update_progress(d, t, p))

            self.after(0, lambda: self._scan_finished(open_ports, cancelled=self._stop_flag, ip=ip))

        threading.Thread(target=_run, daemon=True).start()

    def _update_progress(self, done, total, pct):
        self.progress.set(pct)
        self.progress_label.configure(text=f"{done} / {total}")

    def stop_scan(self):
        self._stop_flag = True
        self.progress_label.configure(text="Stopping...")

    def _scan_finished(self, open_ports, cancelled=False, ip=""):
        self.is_scanning = False
        self.scan_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")

        if cancelled:
            self._log("\n[!] Scan cancelled by user.")
            self.set_status("Scan cancelled", T.NEON_RED)
            self.progress_label.configure(text="Cancelled")
        else:
            self.progress.set(1.0)
            self._log(f"\n{'='*54}")
            self._log(f"Scan complete.  Open ports: {len(open_ports)}")
            if open_ports:
                self._log("Open: " + ", ".join(f"{p}/{s}" for p, s in open_ports))
            else:
                self._log("No open ports found.")
                self._log("Tips: try 127.0.0.1  |  increase wait  |  check firewall")
            self._log(f"{'='*54}")
            self.result_count.configure(text=f"{len(open_ports)} open")
            self.set_status("Scan complete", T.NEON_GREEN)
            self.progress_label.configure(text=f"Done — {len(open_ports)} open")

            try:
                target = self.target_entry.get().strip()
                save_history_entry({
                    "type": "port_scan",
                    "target": target,
                    "summary": f"Scan {target} → {len(open_ports)} open ports"
                })
            except Exception:
                pass

    def _log(self, text: str):
        self.results_box.configure(state="normal")
        self.results_box.insert("end", text + "\n")
        self.results_box.see("end")
        self.results_box.configure(state="disabled")

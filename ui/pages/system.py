"""
System Info page - real-time CPU / Memory / Disk
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import get_system_info
import threading


class SystemPage(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._live = False
        self._job = None
        self._destroyed = False

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        ctk.CTkLabel(
            header, text="SYSTEM INFORMATION", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        self.live_btn = ctk.CTkButton(
            header, text="Live: OFF", width=100, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.toggle_live,
        )
        self.live_btn.pack(side="right", padx=(8, 0))

        refresh_btn = ctk.CTkButton(
            header, text="Refresh", width=90, height=32, font=get_font(12),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh,
        )
        refresh_btn.pack(side="right")

        content = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure((0, 1), weight=1)

        self.info_labels = {}

        left = ctk.CTkFrame(content, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        left.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            left, text="GENERAL", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        for i, (key, label) in enumerate([
            ("hostname", "Hostname"),
            ("os", "OS"),
            ("architecture", "Architecture"),
            ("processor", "Processor"),
            ("boot_time", "Boot Time"),
        ]):
            ctk.CTkLabel(left, text=label, font=get_font(12), text_color=T.TEXT_SECONDARY).grid(
                row=i + 1, column=0, sticky="w", pady=6
            )
            val = ctk.CTkLabel(left, text="—", font=get_mono_font(12), text_color=T.TEXT_PRIMARY)
            val.grid(row=i + 1, column=1, sticky="e", pady=6)
            self.info_labels[key] = val

        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        right.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            right, text="RESOURCES", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        for i, (key, label) in enumerate([
            ("cpu_count", "CPU Cores"),
            ("cpu_percent", "CPU Usage"),
            ("memory_total_gb", "Total Memory"),
            ("memory_used_gb", "Used Memory"),
            ("memory_percent", "Memory Usage"),
            ("disk_usage", "Disk Usage"),
        ]):
            ctk.CTkLabel(right, text=label, font=get_font(12), text_color=T.TEXT_SECONDARY).grid(
                row=i + 1, column=0, sticky="w", pady=6
            )
            val = ctk.CTkLabel(right, text="—", font=get_mono_font(13, "bold"), text_color=T.TEXT_PRIMARY)
            val.grid(row=i + 1, column=1, sticky="e", pady=6)
            self.info_labels[key] = val

        bars_frame = ctk.CTkFrame(content, fg_color="transparent")
        bars_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 24))
        bars_frame.grid_columnconfigure(0, weight=1)

        self.cpu_pct_label = ctk.CTkLabel(
            bars_frame, text="CPU  0%", font=get_mono_font(12, "bold"), text_color=T.NEON_GREEN
        )
        self.cpu_pct_label.grid(row=0, column=0, sticky="w")
        self.cpu_bar = ctk.CTkProgressBar(
            bars_frame, height=14, progress_color=T.NEON_GREEN, fg_color=T.BG_SECONDARY
        )
        self.cpu_bar.grid(row=1, column=0, sticky="ew", pady=(4, 14))
        self.cpu_bar.set(0)

        self.mem_pct_label = ctk.CTkLabel(
            bars_frame, text="MEMORY  0%", font=get_mono_font(12, "bold"), text_color=T.NEON_CYAN
        )
        self.mem_pct_label.grid(row=2, column=0, sticky="w")
        self.mem_bar = ctk.CTkProgressBar(
            bars_frame, height=14, progress_color=T.NEON_CYAN, fg_color=T.BG_SECONDARY
        )
        self.mem_bar.grid(row=3, column=0, sticky="ew", pady=(4, 14))
        self.mem_bar.set(0)

        self.disk_pct_label = ctk.CTkLabel(
            bars_frame, text="DISK  0%", font=get_mono_font(12, "bold"), text_color=T.NEON_PURPLE
        )
        self.disk_pct_label.grid(row=4, column=0, sticky="w")
        self.disk_bar = ctk.CTkProgressBar(
            bars_frame, height=14, progress_color=T.NEON_PURPLE, fg_color=T.BG_SECONDARY
        )
        self.disk_bar.grid(row=5, column=0, sticky="ew", pady=(4, 0))
        self.disk_bar.set(0)

        self.refresh()

    def destroy(self):
        self._destroyed = True
        self._live = False
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        super().destroy()

    def toggle_live(self):
        if self._destroyed:
            return
        self._live = not self._live
        if self._live:
            self.live_btn.configure(text="Live: ON", text_color=T.NEON_GREEN, border_color=T.NEON_GREEN)
            self._schedule_live()
        else:
            self.live_btn.configure(text="Live: OFF", text_color=T.TEXT_SECONDARY, border_color=T.BORDER_COLOR)
            if self._job is not None:
                try:
                    self.after_cancel(self._job)
                except Exception:
                    pass
                self._job = None

    def _schedule_live(self):
        if not self._live or self._destroyed:
            return
        self.refresh()
        try:
            self._job = self.after(1500, self._schedule_live)
        except Exception:
            self._job = None

    def refresh(self):
        if self._destroyed:
            return

        def _load():
            try:
                info = get_system_info()
                if not self._destroyed:
                    self.after(0, lambda: self._update(info))
            except Exception:
                pass

        threading.Thread(target=_load, daemon=True).start()

    def _safe_configure(self, widget, **kwargs):
        if self._destroyed:
            return
        try:
            if widget.winfo_exists():
                widget.configure(**kwargs)
        except Exception:
            pass

    def _update(self, info: dict):
        if self._destroyed:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return

        cpu = float(info.get("cpu_percent", 0) or 0)
        mem = float(info.get("memory_percent", 0) or 0)
        disk = float(info.get("disk_usage", 0) or 0)

        self._safe_configure(self.info_labels["hostname"], text=info.get("hostname", "—"))
        self._safe_configure(self.info_labels["os"], text=info.get("os", "—"))
        self._safe_configure(self.info_labels["architecture"], text=info.get("architecture", "—"))
        proc = str(info.get("processor", "—"))
        self._safe_configure(
            self.info_labels["processor"],
            text=proc[:42] + ("..." if len(proc) > 42 else ""),
        )
        self._safe_configure(self.info_labels["boot_time"], text=info.get("boot_time", "—"))
        self._safe_configure(self.info_labels["cpu_count"], text=str(info.get("cpu_count", "—")))
        self._safe_configure(self.info_labels["cpu_percent"], text=f"{cpu:.1f}%")
        self._safe_configure(self.info_labels["memory_total_gb"], text=f"{info.get('memory_total_gb', 0)} GB")
        self._safe_configure(self.info_labels["memory_used_gb"], text=f"{info.get('memory_used_gb', 0)} GB")
        self._safe_configure(self.info_labels["memory_percent"], text=f"{mem:.1f}%")
        self._safe_configure(self.info_labels["disk_usage"], text=f"{disk:.1f}%")

        try:
            if self.cpu_bar.winfo_exists():
                self.cpu_bar.set(min(cpu / 100.0, 1.0))
            if self.mem_bar.winfo_exists():
                self.mem_bar.set(min(mem / 100.0, 1.0))
            if self.disk_bar.winfo_exists():
                self.disk_bar.set(min(disk / 100.0, 1.0))
        except Exception:
            pass

        self._safe_configure(self.cpu_pct_label, text=f"CPU  {cpu:.1f}%", text_color=T.NEON_RED if cpu >= 85 else T.NEON_GREEN)
        self._safe_configure(self.mem_pct_label, text=f"MEMORY  {mem:.1f}%", text_color=T.NEON_RED if mem >= 85 else T.NEON_CYAN)
        self._safe_configure(self.disk_pct_label, text=f"DISK  {disk:.1f}%")

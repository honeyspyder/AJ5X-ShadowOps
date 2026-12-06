"""
Dashboard page - dense live overview
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import get_system_info, get_local_interfaces, load_history
import threading
import socket
from datetime import datetime


class DashboardPage(ctk.CTkFrame):
    def __init__(self, master, on_navigate=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_navigate = on_navigate or (lambda key: None)
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._live = True
        self._job = None
        self._destroyed = False

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        ctk.CTkLabel(
            header, text="DASHBOARD", font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY
        ).pack(side="left")

        self.clock_label = ctk.CTkLabel(
            header, text="", font=get_mono_font(12), text_color=T.TEXT_SECONDARY
        )
        self.clock_label.pack(side="left", padx=(16, 0))

        self.live_btn = ctk.CTkButton(
            header, text="Live: ON", width=90, height=30, font=get_font(11),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.NEON_GREEN, text_color=T.NEON_GREEN, command=self.toggle_live,
        )
        self.live_btn.pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            header, text="Refresh", width=80, height=30, font=get_font(11),
            fg_color=T.BG_CARD, hover_color=T.BG_HOVER, border_width=1,
            border_color=T.BORDER_COLOR, text_color=T.TEXT_SECONDARY, command=self.refresh_stats,
        ).pack(side="right")

        # Row of big metric cards
        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        metrics.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.metric_cpu = self._metric_card(metrics, 0, "CPU", "0%", T.NEON_GREEN)
        self.metric_mem = self._metric_card(metrics, 1, "MEMORY", "0%", T.NEON_CYAN)
        self.metric_disk = self._metric_card(metrics, 2, "DISK", "0%", T.NEON_PURPLE)
        self.metric_net = self._metric_card(metrics, 3, "LOCAL IP", "—", T.NEON_YELLOW)

        # Bottom content: left system + right network/actions/history
        left = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        left.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            left, text="SYSTEM STATUS", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        self.stats_frame = ctk.CTkFrame(left, fg_color="transparent")
        self.stats_frame.grid(row=1, column=0, sticky="ew", padx=16)
        self.stats_frame.grid_columnconfigure(1, weight=1)

        self.stat_labels = {}
        for i, (key, label) in enumerate([
            ("hostname", "Hostname"),
            ("os", "Operating System"),
            ("architecture", "Architecture"),
            ("cpu_count", "CPU Cores"),
            ("processor", "Processor"),
            ("memory_used_gb", "Memory Used"),
            ("boot_time", "Boot Time"),
        ]):
            ctk.CTkLabel(
                self.stats_frame, text=label, font=get_font(12), text_color=T.TEXT_SECONDARY, anchor="w"
            ).grid(row=i, column=0, sticky="w", pady=4)
            val = ctk.CTkLabel(
                self.stats_frame, text="—", font=get_mono_font(12), text_color=T.TEXT_PRIMARY, anchor="e"
            )
            val.grid(row=i, column=1, sticky="e", pady=4, padx=(8, 0))
            self.stat_labels[key] = val

        # Bars under system stats
        bars = ctk.CTkFrame(left, fg_color="transparent")
        bars.grid(row=2, column=0, sticky="ew", padx=16, pady=(10, 8))
        bars.grid_columnconfigure(0, weight=1)

        self.cpu_pct_label = ctk.CTkLabel(bars, text="CPU  0%", font=get_mono_font(11, "bold"), text_color=T.NEON_GREEN)
        self.cpu_pct_label.grid(row=0, column=0, sticky="w")
        self.cpu_bar = ctk.CTkProgressBar(bars, height=12, progress_color=T.NEON_GREEN, fg_color=T.BG_SECONDARY)
        self.cpu_bar.grid(row=1, column=0, sticky="ew", pady=(2, 8))
        self.cpu_bar.set(0)

        self.mem_pct_label = ctk.CTkLabel(bars, text="MEMORY  0%", font=get_mono_font(11, "bold"), text_color=T.NEON_CYAN)
        self.mem_pct_label.grid(row=2, column=0, sticky="w")
        self.mem_bar = ctk.CTkProgressBar(bars, height=12, progress_color=T.NEON_CYAN, fg_color=T.BG_SECONDARY)
        self.mem_bar.grid(row=3, column=0, sticky="ew", pady=(2, 8))
        self.mem_bar.set(0)

        self.disk_pct_label = ctk.CTkLabel(bars, text="DISK  0%", font=get_mono_font(11, "bold"), text_color=T.NEON_PURPLE)
        self.disk_pct_label.grid(row=4, column=0, sticky="w")
        self.disk_bar = ctk.CTkProgressBar(bars, height=12, progress_color=T.NEON_PURPLE, fg_color=T.BG_SECONDARY)
        self.disk_bar.grid(row=5, column=0, sticky="ew", pady=(2, 12))
        self.disk_bar.set(0)

        # Right column
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=2, column=1, sticky="nsew", padx=(8, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(2, weight=1)

        # Quick actions
        actions = ctk.CTkFrame(right, fg_color=T.BG_CARD, corner_radius=12)
        actions.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        actions.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            actions, text="QUICK ACTIONS", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=14, pady=(12, 8))

        action_items = [
            ("Scanner", "scanner"),
            ("Subnet", "subnet"),
            ("DNS", "dns"),
            ("WHOIS", "whois"),
            ("Ping", "network"),
            ("Terminal", "terminal"),
        ]
        for i, (title, key) in enumerate(action_items):
            r, c = divmod(i, 3)
            ctk.CTkButton(
                actions, text=title, height=36, font=get_font(11),
                fg_color=T.BG_SECONDARY, hover_color=T.BG_HOVER,
                border_width=1, border_color=T.BORDER_COLOR, text_color=T.TEXT_PRIMARY, corner_radius=8,
                command=lambda k=key: self.on_navigate(k),
            ).grid(row=r + 1, column=c, sticky="ew", padx=6, pady=4)

        ctk.CTkLabel(actions, text="").grid(row=3, column=0, pady=4)

        # Network card
        net_card = ctk.CTkFrame(right, fg_color=T.BG_CARD, corner_radius=12)
        net_card.grid(row=1, column=0, sticky="nsew", pady=(0, 8))
        net_card.grid_columnconfigure(0, weight=1)
        net_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            net_card, text="LOCAL NETWORK", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 6))

        self.net_box = ctk.CTkTextbox(
            net_card, font=get_mono_font(11), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8, height=120,
        )
        self.net_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.net_box.insert("1.0", "Loading network...")
        self.net_box.configure(state="disabled")

        # Recent history
        hist_card = ctk.CTkFrame(right, fg_color=T.BG_CARD, corner_radius=12)
        hist_card.grid(row=2, column=0, sticky="nsew")
        hist_card.grid_columnconfigure(0, weight=1)
        hist_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            hist_card, text="RECENT ACTIVITY", font=get_mono_font(13, "bold"), text_color=T.NEON_CYAN
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 6))

        self.hist_box = ctk.CTkTextbox(
            hist_card, font=get_mono_font(11), fg_color=T.BG_SECONDARY,
            text_color=T.TEXT_PRIMARY, corner_radius=8, height=100,
        )
        self.hist_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.hist_box.insert("1.0", "No recent activity.")
        self.hist_box.configure(state="disabled")

        self.refresh_stats()
        self._schedule_live()

    def _metric_card(self, parent, col, title, value, accent):
        card = ctk.CTkFrame(parent, fg_color=T.BG_CARD, corner_radius=12, height=90)
        card.grid(row=0, column=col, sticky="ew", padx=4)
        card.grid_propagate(False)

        ctk.CTkLabel(card, text=title, font=get_mono_font(11, "bold"), text_color=accent).pack(
            anchor="w", padx=14, pady=(12, 0)
        )
        val = ctk.CTkLabel(card, text=value, font=get_mono_font(22, "bold"), text_color=T.TEXT_PRIMARY)
        val.pack(anchor="w", padx=14, pady=(4, 12))
        return val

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
        self.refresh_stats()
        try:
            self._job = self.after(1500, self._schedule_live)
        except Exception:
            self._job = None

    def _safe(self, widget, **kwargs):
        if self._destroyed:
            return
        try:
            if widget.winfo_exists():
                widget.configure(**kwargs)
        except Exception:
            pass

    def refresh_stats(self):
        if self._destroyed:
            return

        def _load():
            try:
                info = get_system_info()
                local_ip = "—"
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    s.settimeout(1)
                    s.connect(("8.8.8.8", 80))
                    local_ip = s.getsockname()[0]
                    s.close()
                except Exception:
                    pass
                ifaces = get_local_interfaces()
                history = load_history()[:8]
                if not self._destroyed:
                    self.after(0, lambda: self._update(info, local_ip, ifaces, history))
            except Exception:
                pass

        threading.Thread(target=_load, daemon=True).start()

    def _update(self, info, local_ip, ifaces, history):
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

        self._safe(self.clock_label, text=datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))

        self._safe(self.metric_cpu, text=f"{cpu:.1f}%", text_color=T.NEON_RED if cpu >= 85 else T.TEXT_PRIMARY)
        self._safe(self.metric_mem, text=f"{mem:.1f}%", text_color=T.NEON_RED if mem >= 85 else T.TEXT_PRIMARY)
        self._safe(self.metric_disk, text=f"{disk:.1f}%")
        self._safe(self.metric_net, text=local_ip)

        mapping = {
            "hostname": info.get("hostname", "—"),
            "os": info.get("os", "—"),
            "architecture": info.get("architecture", "—"),
            "cpu_count": str(info.get("cpu_count", "—")),
            "processor": str(info.get("processor", "—"))[:36],
            "memory_used_gb": f"{info.get('memory_used_gb', 0)} / {info.get('memory_total_gb', 0)} GB",
            "boot_time": info.get("boot_time", "—"),
        }
        for k, v in mapping.items():
            if k in self.stat_labels:
                self._safe(self.stat_labels[k], text=v)

        try:
            if self.cpu_bar.winfo_exists():
                self.cpu_bar.set(min(cpu / 100.0, 1.0))
            if self.mem_bar.winfo_exists():
                self.mem_bar.set(min(mem / 100.0, 1.0))
            if self.disk_bar.winfo_exists():
                self.disk_bar.set(min(disk / 100.0, 1.0))
        except Exception:
            pass

        self._safe(self.cpu_pct_label, text=f"CPU  {cpu:.1f}%", text_color=T.NEON_RED if cpu >= 85 else T.NEON_GREEN)
        self._safe(self.mem_pct_label, text=f"MEMORY  {mem:.1f}%", text_color=T.NEON_RED if mem >= 85 else T.NEON_CYAN)
        self._safe(self.disk_pct_label, text=f"DISK  {disk:.1f}%")

        # Network text
        lines = [f"Primary IP : {local_ip}", ""]
        for iface in ifaces[:5]:
            status = "UP" if iface.get("isup") else "DOWN"
            lines.append(f"{iface['name']}  [{status}]")
            for addr in iface.get("addresses", [])[:2]:
                if not addr.get("v6"):
                    lines.append(f"  └ {addr.get('ip', '—')}")
            lines.append("")
        try:
            if self.net_box.winfo_exists():
                self.net_box.configure(state="normal")
                self.net_box.delete("1.0", "end")
                self.net_box.insert("1.0", "\n".join(lines).strip() or "No interfaces")
                self.net_box.configure(state="disabled")
        except Exception:
            pass

        # History
        if history:
            hlines = []
            for e in history:
                hlines.append(f"[{e.get('timestamp', '—')}] {e.get('summary', e.get('type', '—'))}")
            htext = "\n".join(hlines)
        else:
            htext = "No recent activity.\nScans, pings and lookups will appear here."
        try:
            if self.hist_box.winfo_exists():
                self.hist_box.configure(state="normal")
                self.hist_box.delete("1.0", "end")
                self.hist_box.insert("1.0", htext)
                self.hist_box.configure(state="disabled")
        except Exception:
            pass

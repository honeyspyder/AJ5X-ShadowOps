"""
Subnet Calculator page
"""

import customtkinter as ctk
from core import theme as T
from core.theme import get_font, get_mono_font
from core.utils import calculate_subnet


class SubnetPage(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        title = ctk.CTkLabel(
            header,
            text="SUBNET CALCULATOR",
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
            text="IP Address / CIDR",
            font=get_font(12),
            text_color=T.TEXT_SECONDARY,
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(18, 4))

        entry_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        entry_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 18))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.cidr_entry = ctk.CTkEntry(
            entry_frame,
            placeholder_text="e.g. 192.168.1.0/24  or  10.0.0.5/16",
            height=40,
            font=get_mono_font(14),
            fg_color=T.BG_SECONDARY,
            border_color=T.BORDER_COLOR,
            text_color=T.TEXT_PRIMARY,
        )
        self.cidr_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.cidr_entry.bind("<Return>", lambda e: self.calculate())

        calc_btn = ctk.CTkButton(
            entry_frame,
            text="CALCULATE",
            width=120,
            height=40,
            font=get_mono_font(13, "bold"),
            fg_color=T.NEON_CYAN,
            hover_color="#00B8E0",
            text_color="#0A0A0F",
            command=self.calculate,
        )
        calc_btn.grid(row=0, column=1)

        # Results Card
        results_card = ctk.CTkFrame(self, fg_color=T.BG_CARD, corner_radius=12)
        results_card.grid(row=2, column=0, sticky="nsew")
        results_card.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            results_card,
            text="RESULTS",
            font=get_mono_font(13, "bold"),
            text_color=T.NEON_CYAN,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 14))

        self.result_labels = {}
        fields = [
            ("network", "Network Address"),
            ("broadcast", "Broadcast Address"),
            ("netmask", "Subnet Mask"),
            ("wildcard", "Wildcard Mask"),
            ("prefix", "Prefix Length"),
            ("num_addresses", "Total Addresses"),
            ("num_hosts", "Usable Hosts"),
            ("first_host", "First Usable Host"),
            ("last_host", "Last Usable Host"),
            ("version", "IP Version"),
            ("is_private", "Private Network"),
        ]

        for i, (key, label) in enumerate(fields):
            row = (i // 2) + 1
            col = (i % 2) * 2

            ctk.CTkLabel(
                results_card,
                text=label,
                font=get_font(12),
                text_color=T.TEXT_SECONDARY,
                anchor="w",
            ).grid(row=row, column=col, sticky="w", padx=(20, 8), pady=7)

            val = ctk.CTkLabel(
                results_card,
                text="—",
                font=get_mono_font(13),
                text_color=T.TEXT_PRIMARY,
                anchor="w",
            )
            val.grid(row=row, column=col + 1, sticky="w", padx=(0, 20), pady=7)
            self.result_labels[key] = val

        # Empty spacer at bottom
        results_card.grid_rowconfigure(7, weight=1)

    def calculate(self):
        cidr = self.cidr_entry.get().strip()
        if not cidr:
            return

        result = calculate_subnet(cidr)
        if not result:
            for key in self.result_labels:
                self.result_labels[key].configure(text="Invalid input", text_color=T.NEON_RED)
            return

        display = {
            "network": result["network"],
            "broadcast": result["broadcast"],
            "netmask": result["netmask"],
            "wildcard": result["wildcard"],
            "prefix": f"/{result['prefix']}",
            "num_addresses": f"{result['num_addresses']:,}",
            "num_hosts": f"{result['num_hosts']:,}",
            "first_host": result["first_host"],
            "last_host": result["last_host"],
            "version": f"IPv{result['version']}",
            "is_private": "Yes" if result["is_private"] else "No",
        }

        for key, value in display.items():
            if key in self.result_labels:
                self.result_labels[key].configure(text=value, text_color=T.TEXT_PRIMARY)

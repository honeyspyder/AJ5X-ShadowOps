# ShadowOps Console

**Version 1.0** — Professional dark-themed network & security toolkit for Windows (and partial support elsewhere).

A single desktop app for everyday network ops: scanning, DNS, WHOIS, system monitoring, codecs, and more — cyber dark UI, modular design, background threads so the interface stays responsive.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

| Module | What it does |
|--------|----------------|
| **Dashboard** | Live CPU / RAM / Disk, local network snapshot, recent activity |
| **Port Scanner** | Multi-threaded TCP scan (Common / 1–1024 / full / custom) with progress |
| **Subnet Calculator** | Network, mask, hosts, first/last usable, IPv4/IPv6 |
| **DNS Tools** | Forward & reverse lookup |
| **DNS Changer** | Presets (Google, Cloudflare, Shecan, 403, Radar, AdGuard, Quad9), custom DNS, DHCP reset, flush, **Speed Test + Apply Best** *(Windows, admin)* |
| **WHOIS** | Domain / IP registration info |
| **Ping / Traceroute** | Connectivity and path checks |
| **Net Profile** | Local & public IP, gateway, DNS, Wi‑Fi SSID/signal, interfaces |
| **Interfaces** | Adapter list, UP/DOWN, addresses |
| **Listeners** | Local listening TCP/UDP ports + process names |
| **Codec Tools** | Base64, URL encode/decode, JWT decode (no signature verify) |
| **Terminal** | Embedded command runner with basic safety blocks |
| **System Info** | Live resource bars and system details |
| **History** | Local log of scans, DNS changes, lookups |
| **Settings** | Themes: Cyber Green, Blood Red, Matrix, Cyber Blue |

---

## Requirements

- Python **3.10+**
- Dependencies:

```bash
pip install -r requirements.txt
```

| Package | Purpose |
|---------|---------|
| `customtkinter` | Modern dark UI |
| `Pillow` | Image support for CTk |
| `psutil` | CPU, memory, processes, connections |
| `python-whois` | WHOIS lookups |

---

## Run

```bash
git clone https://github.com/YOUR_USERNAME/ShadowOps.git
cd ShadowOps
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

Or:

```bash
./run.sh
```

### Windows note (DNS Changer)

Changing system DNS requires **Run as Administrator**. Without elevation, lookup/speed-test still work; apply/reset may fail with an access error.

---

## Project structure

```
ShadowOps/
├── main.py                 # App entry
├── requirements.txt
├── run.sh
├── LICENSE
├── README.md
├── core/
│   ├── theme.py            # Themes & colors
│   └── utils.py            # Network, DNS, system, codecs
├── ui/
│   ├── sidebar.py
│   └── pages/              # One module per feature
└── data/                   # Local history / last DNS (created at runtime)
```

---

## Screenshots

> Add screenshots here after first release  
> (`docs/screenshots/dashboard.png`, etc.)

---

## Safety & ethics

- Use only on systems and networks you own or are authorized to test.
- Port scanning and network tools can be sensitive in some environments — follow local law and policy.
- The embedded terminal blocks a few obviously dangerous patterns; it is **not** a full sandbox.
- JWT decode does **not** verify signatures.

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).

---

## Author

Built as a practical ops console for network troubleshooting and security workflows.

Contributions, issues, and feature ideas are welcome.

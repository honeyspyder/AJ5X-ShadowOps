"""
Utility functions for ShadowOps Console
"""

import socket
import ipaddress
import re
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess
import platform
from datetime import datetime
from pathlib import Path

# History storage
HISTORY_FILE = Path(__file__).parent.parent / "data" / "history.json"


def ensure_data_dir():
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not HISTORY_FILE.exists():
        HISTORY_FILE.write_text("[]", encoding="utf-8")


def load_history() -> list:
    ensure_data_dir()
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_history_entry(entry: dict):
    ensure_data_dir()
    history = load_history()
    entry["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.insert(0, entry)
    # Keep last 100
    history = history[:100]
    HISTORY_FILE.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")


def clear_history():
    ensure_data_dir()
    HISTORY_FILE.write_text("[]", encoding="utf-8")


def is_valid_ip(ip: str) -> bool:
    try:
        ipaddress.ip_address(ip.strip())
        return True
    except ValueError:
        return False


def is_valid_hostname(hostname: str) -> bool:
    if not hostname or len(hostname) > 253:
        return False
    pattern = r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63})*$"
    return bool(re.match(pattern, hostname.strip()))


def resolve_hostname(hostname: str) -> str | None:
    try:
        return socket.gethostbyname(hostname.strip())
    except socket.gaierror:
        return None


def reverse_dns(ip: str) -> str | None:
    try:
        return socket.gethostbyaddr(ip.strip())[0]
    except (socket.herror, socket.gaierror):
        return None


def calculate_subnet(ip_cidr: str) -> dict | None:
    try:
        network = ipaddress.ip_network(ip_cidr.strip(), strict=False)
        hosts = list(network.hosts())
        return {
            "network": str(network.network_address),
            "broadcast": str(network.broadcast_address) if network.version == 4 else "N/A",
            "netmask": str(network.netmask),
            "wildcard": str(network.hostmask) if network.version == 4 else "N/A",
            "prefix": network.prefixlen,
            "num_addresses": network.num_addresses,
            "num_hosts": len(hosts),
            "first_host": str(hosts[0]) if hosts else "N/A",
            "last_host": str(hosts[-1]) if hosts else "N/A",
            "version": network.version,
            "is_private": network.is_private,
            "is_global": network.is_global,
        }
    except ValueError:
        return None


def scan_port(ip: str, port: int, timeout: float = 1.2) -> bool:
    """TCP connect scan. Returns True if port is open."""
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        # connect_ex returns 0 on success
        result = sock.connect_ex((ip, int(port)))
        return result == 0
    except (socket.timeout, socket.error, OSError, ValueError):
        return False
    except Exception:
        return False
    finally:
        if sock is not None:
            try:
                sock.close()
            except Exception:
                pass


def scan_ports(ip: str, ports: list[int], timeout: float = 0.8, max_workers: int = 50) -> dict:
    results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_port = {
            executor.submit(scan_port, ip, port, timeout): port
            for port in ports
        }
        for future in as_completed(future_to_port):
            port = future_to_port[future]
            try:
                results[port] = future.result()
            except Exception:
                results[port] = False
    return results


COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1521: "Oracle",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
    6379: "Redis", 8080: "HTTP-Proxy", 8443: "HTTPS-Alt", 27017: "MongoDB",
}


def get_system_info() -> dict:
    import psutil
    from datetime import datetime

    boot_time = datetime.fromtimestamp(psutil.boot_time())
    return {
        "os": f"{platform.system()} {platform.release()}",
        "hostname": platform.node(),
        "architecture": platform.machine(),
        "processor": platform.processor() or "Unknown",
        "cpu_count": psutil.cpu_count(logical=True),
        "cpu_percent": psutil.cpu_percent(interval=0.3),
        "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
        "memory_used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
        "memory_percent": psutil.virtual_memory().percent,
        "boot_time": boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        "disk_usage": round(psutil.disk_usage("/").percent, 1),
    }


def ping_host(host: str, count: int = 4, timeout: int = 2) -> dict:
    """Ping a host and return results."""
    param = "-n" if platform.system().lower() == "windows" else "-c"
    timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
    try:
        cmd = ["ping", param, str(count), timeout_param, str(timeout), host]
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=count * timeout + 5
        )
        output = result.stdout + result.stderr
        success = result.returncode == 0
        return {
            "success": success,
            "output": output.strip(),
            "host": host,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "output": "Ping timed out", "host": host}
    except Exception as e:
        return {"success": False, "output": str(e), "host": host}


def traceroute_host(host: str, max_hops: int = 20) -> dict:
    """Run traceroute / tracert."""
    system = platform.system().lower()
    try:
        if system == "windows":
            cmd = ["tracert", "-h", str(max_hops), host]
        else:
            # Try traceroute first, fallback to tracepath
            cmd = ["traceroute", "-m", str(max_hops), "-w", "2", host]
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=90
        )
        output = result.stdout or result.stderr
        return {
            "success": result.returncode == 0 or bool(output.strip()),
            "output": output.strip() or "No output received",
            "host": host,
        }
    except FileNotFoundError:
        # Fallback for some systems
        try:
            cmd = ["tracepath", host]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return {
                "success": True,
                "output": result.stdout.strip() or result.stderr.strip(),
                "host": host,
            }
        except Exception as e:
            return {"success": False, "output": f"Traceroute not available: {e}", "host": host}
    except subprocess.TimeoutExpired:
        return {"success": False, "output": "Traceroute timed out", "host": host}
    except Exception as e:
        return {"success": False, "output": str(e), "host": host}


def whois_lookup(query: str) -> dict:
    """Perform WHOIS lookup."""
    try:
        import whois
        w = whois.whois(query.strip())
        if not w:
            return {"success": False, "data": "No data returned"}

        # Convert to clean dict
        data = {}
        for key in [
            "domain_name", "registrar", "whois_server", "referral_url",
            "updated_date", "creation_date", "expiration_date",
            "name_servers", "status", "emails", "dnssec",
            "name", "org", "address", "city", "state", "country", "registrant",
        ]:
            val = getattr(w, key, None)
            if val is not None:
                if isinstance(val, list):
                    # Flatten dates etc
                    cleaned = []
                    for item in val:
                        if hasattr(item, "strftime"):
                            cleaned.append(item.strftime("%Y-%m-%d %H:%M:%S"))
                        else:
                            cleaned.append(str(item))
                    data[key] = cleaned
                elif hasattr(val, "strftime"):
                    data[key] = val.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    data[key] = str(val)

        return {"success": True, "data": data, "raw": str(w)}
    except Exception as e:
        return {"success": False, "data": str(e)}


def get_local_interfaces() -> list[dict]:
    """Get local network interfaces."""
    import psutil
    interfaces = []
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        for name, addr_list in addrs.items():
            iface = {"name": name, "addresses": [], "isup": False, "speed": 0}
            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    iface["addresses"].append({"ip": addr.address, "netmask": addr.netmask})
                elif addr.family == socket.AF_INET6:
                    iface["addresses"].append({"ip": addr.address, "netmask": addr.netmask, "v6": True})
            if name in stats:
                iface["isup"] = stats[name].isup
                iface["speed"] = stats[name].speed
            interfaces.append(iface)
    except Exception:
        pass
    return interfaces


def run_command(cmd: str, timeout: int = 30) -> dict:
    """Run a shell command safely (limited)."""
    # Basic safety: block some dangerous patterns
    dangerous = ["rm -rf", "mkfs", "dd if=", ":(){", "shutdown", "reboot", "halt"]
    lower = cmd.lower()
    for d in dangerous:
        if d in lower:
            return {"success": False, "output": "Command blocked for safety."}

    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        output = (result.stdout or "") + (result.stderr or "")
        return {
            "success": result.returncode == 0,
            "output": output.strip() or "(no output)",
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "output": "Command timed out"}
    except Exception as e:
        return {"success": False, "output": str(e)}


DNS_PRESETS = {
    "Google DNS": ("8.8.8.8", "8.8.4.4"),
    "Cloudflare DNS": ("1.1.1.1", "1.0.0.1"),
    "Shecan": ("178.22.122.100", "185.51.200.2"),
    "403 Online": ("10.202.10.202", "10.202.10.102"),
    "Radar Game": ("10.202.10.10", "10.202.10.11"),
    "AdGuard DNS": ("94.140.14.14", "94.140.15.15"),
    "Quad9": ("9.9.9.9", "149.112.112.112"),
}

LAST_DNS_FILE = Path(__file__).parent.parent / "data" / "last_dns.json"


def load_last_dns() -> dict:
    ensure_data_dir()
    try:
        if LAST_DNS_FILE.exists():
            return json.loads(LAST_DNS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def save_last_dns(dns1: str, dns2: str, name: str):
    ensure_data_dir()
    LAST_DNS_FILE.write_text(
        json.dumps({"dns1": dns1, "dns2": dns2, "name": name}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_connected_interfaces_windows() -> list[str]:
    """Return names of Connected interfaces via netsh."""
    if platform.system().lower() != "windows":
        return []
    try:
        result = subprocess.run(
            ["netsh", "interface", "show", "interface"],
            capture_output=True, text=True, timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
        )
        lines = (result.stdout or "").splitlines()
        names = []
        for line in lines:
            # Admin State  State  Type  Interface Name
            parts = line.split()
            if len(parts) >= 4 and parts[1].lower() == "connected":
                # interface name is the rest after first 3 columns
                # netsh columns: Admin State, State, Type, Interface Name
                # Better parse: find "Connected" and take remainder
                idx = line.lower().find("connected")
                if idx >= 0:
                    rest = line[idx + len("connected"):].strip()
                    # rest starts with Type then name - type is often "Dedicated" or "Internal"
                    tokens = rest.split(None, 1)
                    if len(tokens) == 2:
                        names.append(tokens[1].strip())
                    elif len(tokens) == 1:
                        names.append(tokens[0].strip())
        return names
    except Exception:
        return []


def set_dns_windows(interface: str, dns1: str, dns2: str | None = None) -> dict:
    if platform.system().lower() != "windows":
        return {"success": False, "output": "DNS changer is only supported on Windows."}
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    outputs = []
    try:
        r1 = subprocess.run(
            ["netsh", "interface", "ipv4", "set", "dnsservers",
             f"name={interface}", "source=static", f"address={dns1}", "validate=no"],
            capture_output=True, text=True, timeout=20, creationflags=flags,
        )
        outputs.append((r1.stdout or "") + (r1.stderr or ""))
        if r1.returncode != 0:
            msg = (r1.stderr or r1.stdout or "Failed to set primary DNS").strip()
            if "requires elevation" in msg.lower() or "access is denied" in msg.lower():
                return {"success": False, "output": "Administrator privileges required. Run the app as Administrator."}
            return {"success": False, "output": msg or f"Error code {r1.returncode}"}

        if dns2:
            r2 = subprocess.run(
                ["netsh", "interface", "ipv4", "add", "dnsservers",
                 f"name={interface}", f"address={dns2}", "index=2", "validate=no"],
                capture_output=True, text=True, timeout=20, creationflags=flags,
            )
            outputs.append((r2.stdout or "") + (r2.stderr or ""))
        return {"success": True, "output": "\n".join(o.strip() for o in outputs if o.strip()) or "OK"}
    except Exception as e:
        return {"success": False, "output": str(e)}


def reset_dns_windows(interface: str) -> dict:
    if platform.system().lower() != "windows":
        return {"success": False, "output": "Only supported on Windows."}
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        r = subprocess.run(
            ["netsh", "interface", "ipv4", "set", "dnsservers",
             f"name={interface}", "source=dhcp"],
            capture_output=True, text=True, timeout=20, creationflags=flags,
        )
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        if r.returncode != 0:
            if "access is denied" in out.lower() or "elevation" in out.lower():
                return {"success": False, "output": "Administrator privileges required. Run as Administrator."}
            return {"success": False, "output": out or f"Error {r.returncode}"}
        return {"success": True, "output": out or "Reset to DHCP"}
    except Exception as e:
        return {"success": False, "output": str(e)}


def show_dns_windows(interface: str) -> str:
    if platform.system().lower() != "windows":
        return "Only supported on Windows."
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        r = subprocess.run(
            ["netsh", "interface", "ipv4", "show", "dnsservers", f"name={interface}"],
            capture_output=True, text=True, timeout=15, creationflags=flags,
        )
        return ((r.stdout or "") + (r.stderr or "")).strip() or "No data"
    except Exception as e:
        return str(e)


def flush_dns_windows() -> dict:
    if platform.system().lower() != "windows":
        return {"success": False, "output": "Only supported on Windows."}
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        r = subprocess.run(
            ["ipconfig", "/flushdns"],
            capture_output=True, text=True, timeout=15, creationflags=flags,
        )
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return {"success": r.returncode == 0, "output": out or "Flushed"}
    except Exception as e:
        return {"success": False, "output": str(e)}


def apply_dns_all_interfaces(dns1: str, dns2: str | None, name: str) -> dict:
    """Apply DNS to all connected Windows interfaces, flush, save last."""
    interfaces = get_connected_interfaces_windows()
    if not interfaces:
        # fallback: try common names
        interfaces = ["Wi-Fi", "Ethernet", "Ethernet 2", "Wi-Fi 2", "Local Area Connection"]
    results = []
    ok_count = 0
    for iface in interfaces:
        res = set_dns_windows(iface, dns1, dns2)
        results.append(f"[{iface}] {'OK' if res['success'] else res['output']}")
        if res["success"]:
            ok_count += 1
    flush = flush_dns_windows()
    results.append(f"[flushdns] {flush.get('output', '')}")
    if ok_count > 0:
        save_last_dns(dns1, dns2 or "", name)
        save_history_entry({
            "type": "dns_change",
            "target": name,
            "summary": f"DNS → {name} ({dns1}" + (f" / {dns2}" if dns2 else "") + ")",
        })
    return {
        "success": ok_count > 0,
        "ok_count": ok_count,
        "interfaces": interfaces,
        "output": "\n".join(results),
    }


def reset_dns_all_interfaces() -> dict:
    interfaces = get_connected_interfaces_windows()
    if not interfaces:
        interfaces = ["Wi-Fi", "Ethernet", "Ethernet 2", "Wi-Fi 2", "Local Area Connection"]
    results = []
    ok_count = 0
    for iface in interfaces:
        res = reset_dns_windows(iface)
        results.append(f"[{iface}] {'OK' if res['success'] else res['output']}")
        if res["success"]:
            ok_count += 1
    flush = flush_dns_windows()
    results.append(f"[flushdns] {flush.get('output', '')}")
    if ok_count > 0:
        save_history_entry({"type": "dns_reset", "target": "DHCP", "summary": "DNS reset to Automatic (DHCP)"})
    return {
        "success": ok_count > 0,
        "ok_count": ok_count,
        "output": "\n".join(results),
    }


def get_public_ip(timeout: float = 4.0) -> str:
    import urllib.request
    urls = [
        "https://api.ipify.org",
        "https://ifconfig.me/ip",
        "https://icanhazip.com",
    ]
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                ip = resp.read().decode("utf-8", errors="ignore").strip()
                if ip:
                    return ip
        except Exception:
            continue
    return "—"


def get_default_gateway() -> str:
    try:
        if platform.system().lower() == "windows":
            r = subprocess.run(
                ["route", "print", "0.0.0.0"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
            for line in (r.stdout or "").splitlines():
                parts = line.split()
                if len(parts) >= 3 and parts[0] == "0.0.0.0":
                    return parts[2]
        else:
            r = subprocess.run(["ip", "route"], capture_output=True, text=True, timeout=10)
            for line in (r.stdout or "").splitlines():
                if line.startswith("default"):
                    parts = line.split()
                    if "via" in parts:
                        return parts[parts.index("via") + 1]
    except Exception:
        pass
    return "—"


def get_wifi_info_windows() -> dict:
    info = {"ssid": "—", "signal": "—", "radio": "—", "bssid": "—"}
    if platform.system().lower() != "windows":
        return info
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        r = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=15, creationflags=flags,
        )
        for line in (r.stdout or "").splitlines():
            low = line.strip()
            if low.lower().startswith("ssid") and "bssid" not in low.lower():
                info["ssid"] = low.split(":", 1)[-1].strip() or "—"
            elif low.lower().startswith("bssid"):
                info["bssid"] = low.split(":", 1)[-1].strip() or "—"
            elif "signal" in low.lower():
                info["signal"] = low.split(":", 1)[-1].strip() or "—"
            elif "radio type" in low.lower():
                info["radio"] = low.split(":", 1)[-1].strip() or "—"
    except Exception:
        pass
    return info


def get_current_dns_servers() -> list[str]:
    servers = []
    try:
        if platform.system().lower() == "windows":
            flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            r = subprocess.run(
                ["netsh", "interface", "ipv4", "show", "dnsservers"],
                capture_output=True, text=True, timeout=15, creationflags=flags,
            )
            for line in (r.stdout or "").splitlines():
                line = line.strip()
                # lines like "1.1.1.1" or "DNS servers configured statically: 8.8.8.8"
                for part in line.replace(",", " ").split():
                    try:
                        ipaddress.ip_address(part)
                        if part not in servers:
                            servers.append(part)
                    except ValueError:
                        continue
        else:
            # parse /etc/resolv.conf
            resolv = Path("/etc/resolv.conf")
            if resolv.exists():
                for line in resolv.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if line.strip().startswith("nameserver"):
                        parts = line.split()
                        if len(parts) >= 2 and parts[1] not in servers:
                            servers.append(parts[1])
    except Exception:
        pass
    return servers


def get_network_profile() -> dict:
    local_ip = "—"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass
    wifi = get_wifi_info_windows()
    return {
        "hostname": platform.node(),
        "local_ip": local_ip,
        "public_ip": get_public_ip(),
        "gateway": get_default_gateway(),
        "dns_servers": get_current_dns_servers(),
        "wifi": wifi,
        "interfaces": get_local_interfaces(),
        "os": f"{platform.system()} {platform.release()}",
    }


def get_listening_ports() -> list[dict]:
    """Local listening TCP/UDP sockets with process info."""
    import psutil
    rows = []
    seen = set()
    try:
        for c in psutil.net_connections(kind="inet"):
            is_tcp_listen = (c.type == socket.SOCK_STREAM and c.status == psutil.CONN_LISTEN)
            is_udp = (c.type == socket.SOCK_DGRAM)
            if not is_tcp_listen and not is_udp:
                continue
            laddr = c.laddr
            if not laddr:
                continue
            ip = getattr(laddr, "ip", None) or (laddr[0] if isinstance(laddr, tuple) else str(laddr))
            port = getattr(laddr, "port", None) or (laddr[1] if isinstance(laddr, tuple) else None)
            if port is None:
                continue
            proto = "UDP" if is_udp else "TCP"
            key = (proto, str(ip), int(port))
            if key in seen:
                continue
            seen.add(key)
            proc_name = "—"
            if c.pid:
                try:
                    proc_name = psutil.Process(c.pid).name()
                except Exception:
                    proc_name = f"pid:{c.pid}"
            rows.append({
                "proto": proto,
                "ip": str(ip),
                "port": int(port),
                "pid": c.pid or 0,
                "process": proc_name,
                "status": c.status,
            })
    except Exception as e:
        rows.append({"proto": "ERR", "ip": "—", "port": 0, "pid": 0, "process": str(e), "status": "ERROR"})
    rows.sort(key=lambda x: (x["port"], x["proto"]))
    return rows


def dns_query_time(server: str, hostname: str = "google.com", timeout: float = 2.5) -> dict:
    """Resolve hostname using a specific DNS server; return latency ms."""
    try:
        import concurrent.futures

        def _resolve():
            # Use system resolver is not server-specific easily without dnspython.
            # Fallback approach: measure UDP DNS query manually.
            return _raw_dns_a_query(server, hostname, timeout)

        start = time.perf_counter()
        answers = _resolve()
        ms = (time.perf_counter() - start) * 1000
        return {
            "server": server,
            "ok": bool(answers),
            "ms": round(ms, 1),
            "answers": answers,
            "error": "" if answers else "No answer",
        }
    except Exception as e:
        return {"server": server, "ok": False, "ms": None, "answers": [], "error": str(e)}


def _raw_dns_a_query(server: str, hostname: str, timeout: float = 2.5) -> list[str]:
    """Minimal DNS A query over UDP without external deps."""
    import struct
    import random

    def encode_name(name: str) -> bytes:
        parts = name.strip(".").split(".")
        out = b""
        for p in parts:
            b = p.encode("utf-8")
            out += bytes([len(b)]) + b
        return out + b"\x00"

    txid = random.randint(0, 65535)
    header = struct.pack(">HHHHHH", txid, 0x0100, 1, 0, 0, 0)
    question = encode_name(hostname) + struct.pack(">HH", 1, 1)  # A IN
    packet = header + question

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(packet, (server, 53))
        data, _ = sock.recvfrom(512)
    finally:
        sock.close()

    if len(data) < 12:
        return []
    r_txid, flags, qd, an, ns, ar = struct.unpack(">HHHHHH", data[:12])
    if r_txid != txid or an == 0:
        return []

    # skip question
    i = 12
    while i < len(data) and data[i] != 0:
        i += data[i] + 1
    i += 5  # null + type + class

    answers = []
    for _ in range(an):
        if i >= len(data):
            break
        # name (possibly pointer)
        if data[i] & 0xC0 == 0xC0:
            i += 2
        else:
            while i < len(data) and data[i] != 0:
                i += data[i] + 1
            i += 1
        if i + 10 > len(data):
            break
        rtype, rclass, ttl, rdlen = struct.unpack(">HHIH", data[i:i + 10])
        i += 10
        rdata = data[i:i + rdlen]
        i += rdlen
        if rtype == 1 and rdlen == 4:
            answers.append(".".join(str(b) for b in rdata))
    return answers


def dns_speed_test(servers: list[str] | None = None, hostname: str = "google.com") -> list[dict]:
    if not servers:
        servers = []
        for _, (a, b) in DNS_PRESETS.items():
            servers.extend([a, b])
        # unique preserve order
        seen = set()
        servers = [s for s in servers if not (s in seen or seen.add(s))]
    results = []
    with ThreadPoolExecutor(max_workers=min(12, len(servers) or 1)) as ex:
        futs = {ex.submit(dns_query_time, s, hostname): s for s in servers}
        for fut in as_completed(futs):
            results.append(fut.result())
    results.sort(key=lambda r: (0 if r["ok"] else 1, r["ms"] if r["ms"] is not None else 99999))
    return results


def b64_encode(text: str) -> str:
    import base64
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def b64_decode(text: str) -> str:
    import base64
    raw = text.strip()
    pad = "=" * (-len(raw) % 4)
    return base64.b64decode(raw + pad).decode("utf-8", errors="replace")


def url_encode(text: str) -> str:
    from urllib.parse import quote
    return quote(text, safe="")


def url_decode(text: str) -> str:
    from urllib.parse import unquote
    return unquote(text)


def jwt_decode(token: str) -> dict:
    import base64
    import json as _json
    parts = token.strip().split(".")
    if len(parts) < 2:
        return {"ok": False, "error": "Invalid JWT format (need header.payload.signature)"}
    def _b64url(data: str):
        pad = "=" * (-len(data) % 4)
        return base64.urlsafe_b64decode(data + pad)
    try:
        header = _json.loads(_b64url(parts[0]))
        payload = _json.loads(_b64url(parts[1]))
        return {
            "ok": True,
            "header": header,
            "payload": payload,
            "signature": parts[2] if len(parts) > 2 else "",
            "note": "Signature is NOT verified",
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

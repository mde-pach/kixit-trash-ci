"""What can GitHub-hosted runners learn about their network, and reach of each other, with nothing
but GitHub (artifacts are the only meeting point)?

python netprobe.py discover <name> <out.json>   addresses, cloud metadata (public IP, network), gateway
python netprobe.py listen <name>                TCP 47000 + UDP 47001 listeners, log every inbound
python netprobe.py probe <name> <peer.json>...  ping / TCP / UDP to every private and public peer address
python netprobe.py punch <name> <seconds> <peer.json>...  send UDP from 47002 to each peer's public IP:47002
                                                 while listening on it: works if NATs keep ports
"""

import json
import socket
import subprocess
import sys
import threading
import time
import urllib.request

TCP, UDP, PUNCH = 47000, 47001, 47002


def get(url: str, headers: dict[str, str] | None = None, method: str = "GET") -> str | None:
    try:
        req = urllib.request.Request(url, headers=headers or {}, method=method)
        with urllib.request.urlopen(req, timeout=3) as r:
            return r.read().decode()[:4000]
    except Exception as e:  # noqa: BLE001 - report, don't fail
        return f"ERR {type(e).__name__}: {e}"[:200]


def discover(name: str, out: str) -> None:
    info: dict[str, object] = {"name": name}
    cmd = {"win32": ["ipconfig", "/all"], "darwin": ["ifconfig"]}.get(sys.platform, ["ip", "addr"])
    info["ifaces"] = subprocess.run(cmd, capture_output=True, text=True).stdout[-3000:]
    route = {"win32": ["route", "print", "-4"], "darwin": ["netstat", "-rn", "-f", "inet"]}.get(sys.platform, ["ip", "route"])
    info["routes"] = subprocess.run(route, capture_output=True, text=True).stdout[-2500:]
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("140.82.112.3", 443))  # github.com range: only picks the outbound interface, sends nothing
    info["private"] = s.getsockname()[0]
    azure = get("http://169.254.169.254/metadata/instance?api-version=2021-02-01", {"Metadata": "true"})
    info["azure_imds"] = azure
    info["azure_lb"] = get("http://169.254.169.254/metadata/loadbalancer?api-version=2020-10-01", {"Metadata": "true"})
    token = get("http://169.254.169.254/latest/api/token", {"X-aws-ec2-metadata-token-ttl-seconds": "60"}, "PUT")
    aws_h = {"X-aws-ec2-metadata-token": token} if token and not token.startswith("ERR") else {}
    info["aws_public_ipv4"] = get("http://169.254.169.254/latest/meta-data/public-ipv4", aws_h)
    info["aws_az"] = get("http://169.254.169.254/latest/meta-data/placement/availability-zone", aws_h)
    info["wireserver"] = get("http://168.63.129.16/?comp=versions")
    public: list[str] = []
    try:
        meta = json.loads(azure or "")
        for nic in meta["network"]["interface"]:
            for ip in nic["ipv4"]["ipAddress"]:
                if ip.get("publicIpAddress"):
                    public.append(ip["publicIpAddress"])
    except Exception:  # noqa: BLE001
        pass
    aws_ip = info["aws_public_ipv4"]
    if isinstance(aws_ip, str) and aws_ip and not aws_ip.startswith("ERR") and "<" not in aws_ip:
        public.append(aws_ip.strip())
    try:
        lb = json.loads(str(info["azure_lb"]))["loadbalancer"]["outboundRules"]
        info["public_egress"] = lb[0]["frontendIpAddress"]
    except Exception:  # noqa: BLE001
        info["public_egress"] = public[0] if public else ""
    public += [str(info["public_egress"])] if info["public_egress"] and info["public_egress"] not in public else []
    info["public"] = public
    print(json.dumps({k: v for k, v in info.items() if k not in ("ifaces", "routes")}, indent=1)[:6000])
    print("---- interfaces\n" + str(info["ifaces"]) + "\n---- routes\n" + str(info["routes"]))
    json.dump(info, open(out, "w"))


def listen(name: str) -> None:
    def tcp() -> None:
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("0.0.0.0", TCP))
        s.listen(16)
        while True:
            c, a = s.accept()
            print(f"RESULT {name}: TCP inbound from {a}", flush=True)
            c.sendall(name.encode())
            c.close()

    def udp() -> None:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind(("0.0.0.0", UDP))
        while True:
            data, a = s.recvfrom(256)
            print(f"RESULT {name}: UDP inbound {data!r} from {a}", flush=True)
            s.sendto(name.encode(), a)

    threading.Thread(target=tcp, daemon=True).start()
    threading.Thread(target=udp, daemon=True).start()
    time.sleep(3000)


def ping(addr: str) -> bool:
    cmd = ["ping", "-n", "2", "-w", "1500", addr] if sys.platform == "win32" else ["ping", "-c", "2", "-W", "2" if sys.platform != "darwin" else "2000", addr]
    return subprocess.run(cmd, capture_output=True).returncode == 0


def probe(name: str, files: list[str]) -> None:
    for path in files:
        peer = json.load(open(path))
        for kind, addr in [("private", peer["private"])] + [("public", a) for a in peer["public"]]:
            label = f"{name} -> {peer['name']} {kind} {addr}"
            print(f"RESULT {label}: ping {'OK' if ping(addr) else 'no'}", flush=True)
            for port in (TCP, 22, 443, 3389):
                s = socket.socket()
                s.settimeout(3)
                try:
                    s.connect((addr, port))
                    print(f"RESULT {label}: TCP {port} CONNECTED", flush=True)
                except OSError as e:
                    print(f"RESULT {label}: TCP {port} {type(e).__name__}", flush=True)
                finally:
                    s.close()
            u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            u.settimeout(3)
            try:
                u.sendto(name.encode(), (addr, UDP))
                data, a = u.recvfrom(256)
                print(f"RESULT {label}: UDP reply {data!r} from {a}", flush=True)
            except OSError as e:
                print(f"RESULT {label}: UDP {type(e).__name__}", flush=True)


def punch(name: str, seconds: int, files: list[str]) -> None:
    targets = [(json.load(open(p))["name"], a) for p in files for a in json.load(open(p))["public"]]
    print(f"punching towards {targets}", flush=True)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("0.0.0.0", PUNCH))
    s.settimeout(0.5)
    end = time.monotonic() + seconds
    seen: set[str] = set()
    while time.monotonic() < end:
        for peer, addr in targets:
            s.sendto(f"punch from {name}".encode(), (addr, PUNCH))
        try:
            data, a = s.recvfrom(256)
            key = f"{data!r} from {a}"
            if key not in seen:
                seen.add(key)
                print(f"RESULT {name}: PUNCH received {key}", flush=True)
        except OSError:
            pass
    print(f"RESULT {name}: punch done, {len(seen)} distinct inbound", flush=True)


match sys.argv[1]:
    case "discover":
        discover(sys.argv[2], sys.argv[3])
    case "listen":
        listen(sys.argv[2])
    case "probe":
        probe(sys.argv[2], sys.argv[3:])
    case "punch":
        punch(sys.argv[2], int(sys.argv[3]), sys.argv[4:])

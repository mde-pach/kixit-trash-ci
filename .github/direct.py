"""Direct runner-to-runner reachability; only GitHub artifacts are used as the meeting point.

python direct.py listen <name>          background TCP listener on 47000 (IPv4 + IPv6), logs inbound
python direct.py addresses <out.json>   this runner's non-loopback, non-link-local addresses
python direct.py probe <name> <file>... try TCP to every address in the peers' address files
"""

import json
import socket
import subprocess
import sys
import threading
import time

PORT = 47000


def addresses() -> list[str]:
    cmd = ["ipconfig"] if sys.platform == "win32" else (["ifconfig"] if sys.platform == "darwin" else ["ip", "-o", "addr"])
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    found: set[str] = set()
    for tok in out.replace("/", " ").replace("%", " ").replace("(", " ").split():
        for fam in (socket.AF_INET, socket.AF_INET6):
            try:
                socket.inet_pton(fam, tok)
                found.add(tok)
            except OSError:
                pass
    skip = ("127.", "::1", "fe80", "169.254", "255.", "0.")
    return sorted(a for a in found if not a.startswith(skip) and a not in ("::",) and not a.endswith(".255"))


def listen(name: str) -> None:
    def serve(fam: int, host: str) -> None:
        s = socket.socket(fam, socket.SOCK_STREAM)
        if fam == socket.AF_INET6:
            s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, PORT))
        s.listen(16)
        while True:
            c, addr = s.accept()
            print(f"RESULT {name}: INBOUND from {addr[0]}", flush=True)
            c.sendall(name.encode())
            c.close()

    for fam, host in ((socket.AF_INET, "0.0.0.0"), (socket.AF_INET6, "::")):
        threading.Thread(target=serve, args=(fam, host), daemon=True).start()
    time.sleep(1800)


def probe(name: str, files: list[str]) -> None:
    for path in files:
        peer = path.split("addr-")[-1].removesuffix(".json")
        for addr in json.load(open(path)):
            fam = socket.AF_INET6 if ":" in addr else socket.AF_INET
            s = socket.socket(fam, socket.SOCK_STREAM)
            s.settimeout(4)
            t = time.monotonic()
            try:
                s.connect((addr, PORT))
                who = s.recv(64).decode()
                print(f"RESULT {name}: REACHED {peer} at {addr} ({who}) in {(time.monotonic()-t)*1000:.0f}ms", flush=True)
            except OSError as e:
                print(f"RESULT {name}: no route to {peer} at {addr}: {type(e).__name__}", flush=True)
            finally:
                s.close()


match sys.argv[1]:
    case "listen":
        listen(sys.argv[2])
    case "addresses":
        mine = addresses()
        print(f"own addresses: {mine}")
        json.dump(mine, open(sys.argv[2], "w"))
    case "probe":
        probe(sys.argv[2], sys.argv[3:])

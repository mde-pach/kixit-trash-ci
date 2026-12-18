"""Hole punching with no reflector: one UDP socket per runner sweeps every port of each peer's public
IP (learned from the cloud metadata service). With independent mapping, the socket's public port is
the same for every destination, so once both sides have swept, packets meet. The first packet that
arrives reveals the peer's real port; then measure the round trip on that path.

python sweep.py <name> <seconds> <peer.json>...    (env SWEEP_PORT, SWEEP_OUT, SWEEP_RTT=0)
"""

import json
import os
import socket
import sys
import time

PORT = int(os.environ.get("SWEEP_PORT", "47003"))
name, seconds, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
peers = {json.load(open(p))["name"]: json.load(open(p))["public_egress"] for p in files}
print(f"sweeping {peers}", flush=True)

# A peer without a known public IP (macOS: no cloud metadata) is looked for among GitHub's published
# egress ranges for that runner type, on a window of ports around our own (NATs that keep or nearly
# keep the source port). Ranges come from `gh api meta` (file in SWEEP_CANDIDATES).
WINDOW = int(os.environ.get("SWEEP_WINDOW", "64"))
candidates: list[str] = json.load(open(os.environ["SWEEP_CANDIDATES"])) if os.environ.get("SWEEP_CANDIDATES") else []


def targets(peer: str, ip: str) -> list[tuple[str, int]]:
    if ip:
        return [(ip, port) for port in range(1024, 65536)]
    return [(c, port) for port in range(PORT - WINDOW, PORT + WINDOW + 1) for c in candidates]


plan = {peer: targets(peer, ip) for peer, ip in peers.items()}
print({peer: len(t) for peer, t in plan.items()}, "packets per sweep", flush=True)
unknown_ok = set(candidates)

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 22)
s.bind(("0.0.0.0", PORT))
s.setblocking(False)

found: dict[str, tuple[str, int]] = {}
by_ip = {ip: n for n, ip in peers.items()}
hello = f"hello from {name}".encode()
start = time.monotonic()
sweeps = 0


def drain() -> None:
    while True:
        try:
            data, addr = s.recvfrom(512)
        except BlockingIOError:
            return
        except OSError:
            return
        peer = by_ip.get(addr[0]) or (data.decode(errors="replace").removeprefix("hello from ").strip() if data.startswith(b"hello from ") else addr[0])
        if peer in peers and not peers[peer]:
            peers[peer] = addr[0]
            by_ip[addr[0]] = peer
            print(f"RESULT {name}: learned {peer} is {addr[0]}:{addr[1]} (we listen on {PORT})", flush=True)
        if data.startswith(b"ping "):
            s.sendto(b"pong " + data[5:], addr)
        if peer not in found and not data.startswith(b"pong"):
            found[peer] = addr
            print(f"RESULT {name}: REACHED by {peer} from {addr} after {time.monotonic()-start:.1f}s, {sweeps} sweeps ({data[:40]!r})", flush=True)


while time.monotonic() - start < seconds and len(found) < len(peers):
    for peer in list(peers):
        if peer in found:
            continue
        for i, target in enumerate(plan[peer]):
            try:
                s.sendto(hello, target)
            except (BlockingIOError, OSError):
                time.sleep(0.001)
            if i % 2048 == 0:
                drain()
                if peer in found:
                    break
    sweeps += 1
    drain()
for peer, addr in found.items():  # keep the mapping alive and confirm both ways
    for _ in range(20):
        s.sendto(hello, addr)

if os.environ.get("SWEEP_OUT"):  # hand the endpoints over (e.g. to WireGuard) and stop
    json.dump({p: f"{a[0]}:{a[1]}" for p, a in found.items()}, open(os.environ["SWEEP_OUT"], "w"))
# answer pings for a while, and measure our own
t_end = time.monotonic() + (40 if os.environ.get("SWEEP_RTT", "1") == "1" else 0)
rtts: dict[str, list[float]] = {p: [] for p in found}
seq = 0
while time.monotonic() < t_end:
    for peer, addr in found.items():
        seq += 1
        s.sendto(f"ping {seq} {time.monotonic()}".encode(), addr)
    time.sleep(0.05)
    while True:
        try:
            data, addr = s.recvfrom(512)
        except (BlockingIOError, OSError):
            break
        if data.startswith(b"ping "):
            s.sendto(b"pong " + data[5:], addr)
        elif data.startswith(b"pong "):
            sent = float(data.split()[2])
            peer = by_ip.get(addr[0], addr[0])
            rtts.setdefault(peer, []).append((time.monotonic() - sent) * 1000)
for peer, values in rtts.items():
    if values:
        values.sort()
        print(f"RESULT {name}: RTT to {peer} median {values[len(values)//2]:.1f}ms p90 {values[int(len(values)*0.9)]:.1f}ms over {len(values)} pongs", flush=True)
    else:
        print(f"RESULT {name}: no pong from {peer}", flush=True)
print(f"RESULT {name}: done after {time.monotonic()-start:.0f}s, {sweeps} sweeps, reached {sorted(found)} of {sorted(peers)}", flush=True)

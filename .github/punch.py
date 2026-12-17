"""UDP hole-punching probe between GitHub runners.

python punch.py <name> <peer1,peer2>
 1. learns this runner's public UDP mapping from two STUN servers (same local port)
 2. writes ep-<name>.txt, then keeps the mapping alive until go.txt exists
 3. sends to / listens from each peer's mapping for 40s, then measures round trips
"""
import os, socket, struct, sys, time

PORT = 40000
STUN = [("stun.l.google.com", 19302), ("stun.cloudflare.com", 3478)]
name, peer_names = sys.argv[1], sys.argv[2].split(",")


def say(msg: str) -> None:
    print(f"RESULT {name}: {msg}", flush=True)


def stun(sock: socket.socket, server: tuple[str, int]) -> tuple[str, int]:
    tid = os.urandom(12)
    sock.sendto(struct.pack("!HHI", 1, 0, 0x2112A442) + tid, server)
    sock.settimeout(3)
    while True:
        data, _ = sock.recvfrom(2048)
        if data[8:20] == tid:
            break
    i = 20
    while i < len(data):
        t, n = struct.unpack("!HH", data[i : i + 4])
        v = data[i + 4 : i + 4 + n]
        if t == 0x0020:  # XOR-MAPPED-ADDRESS
            port = struct.unpack("!H", v[2:4])[0] ^ 0x2112
            ip = socket.inet_ntoa(bytes(a ^ b for a, b in zip(v[4:8], struct.pack("!I", 0x2112A442))))
            return ip, port
        i += 4 + n + (-n % 4)
    raise RuntimeError("no mapped address")


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", PORT))
maps = [stun(sock, s) for s in STUN]
kind = "same mapping for both servers (punchable)" if len(set(maps)) == 1 else "different mapping per server (symmetric NAT)"
say(f"public mapping {maps} -> {kind}")
open(f"ep-{name}.txt", "w").write(f"{maps[0][0]}:{maps[0][1]}")

while not os.path.exists("go.txt"):  # keep the NAT mapping alive while waiting for peers
    time.sleep(10)
    try:
        now = stun(sock, STUN[0])
        if now != maps[0]:
            say(f"mapping changed to {now}")
    except Exception:
        pass

peers = {}
for p in peer_names:
    ip, port = open(f"ep-{p}.txt").read().split(":")
    peers[(ip, int(port))] = p
got: dict[str, float] = {}
t0 = time.monotonic()
sock.settimeout(0.2)
while time.monotonic() - t0 < 40 and len(got) < len(peers):
    for addr in peers:
        sock.sendto(b"hello", addr)
    try:
        data, addr = sock.recvfrom(2048)
        who = peers.get(addr)
        if who and who not in got:
            got[who] = time.monotonic() - t0
            say(f"direct packet from {who} after {got[who]:.1f}s")
    except (socket.timeout, ConnectionResetError, OSError):
        pass
for p in peers.values():
    if p not in got:
        say(f"NOTHING from {p} in 40s")
# keep answering for a while so peers can measure their round trips, and measure ours
sock.settimeout(0.5)
rtts: dict[str, list[float]] = {p: [] for p in got}
end = time.monotonic() + 20
while time.monotonic() < end:
    for addr, p in peers.items():
        if p in got:
            sock.sendto(b"ping" + struct.pack("!d", time.monotonic()), addr)
    try:
        while True:
            data, addr = sock.recvfrom(2048)
            if data.startswith(b"ping"):
                sock.sendto(b"pong" + data[4:], addr)
            elif data.startswith(b"pong") and addr in peers:
                rtts[peers[addr]].append((time.monotonic() - struct.unpack("!d", data[4:12])[0]) * 1000)
    except (socket.timeout, ConnectionResetError, OSError):
        pass
for p, r in rtts.items():
    if r:
        r.sort()
        say(f"round trip to {p}: median {r[len(r) // 2]:.1f} ms over {len(r)} pings")
say("DONE")

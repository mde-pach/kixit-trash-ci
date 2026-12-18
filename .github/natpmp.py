"""Ask the default gateway for its public address over NAT-PMP (RFC 6886) and PCP (RFC 6887),
and look for UPnP gateways: standard ways for a host behind NAT to learn its mapping, no outside server."""

import socket
import struct
import subprocess
import sys


def gateway() -> str:
    if sys.platform == "darwin":
        out = subprocess.run(["route", "-n", "get", "default"], capture_output=True, text=True).stdout
        return next(l.split()[-1] for l in out.splitlines() if "gateway" in l)
    if sys.platform == "win32":
        out = subprocess.run(["powershell", "-Command", "(Get-NetRoute -DestinationPrefix 0.0.0.0/0).NextHop"], capture_output=True, text=True).stdout
        return out.split()[0]
    return subprocess.run(["ip", "route", "show", "default"], capture_output=True, text=True).stdout.split()[2]


gw = gateway()
print(f"gateway {gw}")
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2)
for label, payload in (
    ("NAT-PMP public address", b"\x00\x00"),
    ("NAT-PMP UDP mapping 51820", struct.pack("!BBHHHI", 0, 1, 0, 51820, 51820, 600)),
    ("PCP announce", bytes([2, 0, 0, 0]) + b"\x00" * 4 + b"\x00" * 16),
):
    try:
        s.sendto(payload, (gw, 5351))
        data, _ = s.recvfrom(1100)
        print(f"RESULT {label}: answer {data.hex()}")
        if label.startswith("NAT-PMP public") and len(data) >= 12:
            print(f"RESULT public address {socket.inet_ntoa(data[8:12])}")
    except OSError as e:
        print(f"RESULT {label}: {type(e).__name__}")

m = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
m.settimeout(3)
try:
    m.sendto(b'M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 2\r\nST: ssdp:all\r\n\r\n', ("239.255.255.250", 1900))
except OSError as e:
    print(f"RESULT UPnP: cannot send ({e})")
try:
    while True:
        data, a = m.recvfrom(2000)
        print(f"RESULT UPnP answer from {a}: {data[:200]!r}")
except OSError:
    print("RESULT UPnP: no (more) answers")

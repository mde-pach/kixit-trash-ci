"""Write this runner's WireGuard config from the swept endpoints.

python wg-peers.py <me.json> <endpoints.json> <out.conf> <peer.json>...
Hub (ubuntu) peers with everyone; the others only with the hub. Addresses: hub .1, windows .2, macos .3
"""

import json
import sys

ADDR = {"ubuntu-latest": "10.99.0.1", "windows-latest": "10.99.0.2", "macos-latest": "10.99.0.3"}
me = json.load(open(sys.argv[1]))
endpoints: dict[str, str] = json.load(open(sys.argv[2]))
lines = ["[Interface]", f"PrivateKey = {open('wg.key').read().strip()}", "ListenPort = 51820", ""]
for path in sys.argv[4:]:
    peer = json.load(open(path))
    if peer["name"] not in endpoints:
        print(f"no endpoint for {peer['name']}, skipped")
        continue
    lines += [
        "[Peer]",
        f"PublicKey = {peer['wg_pub']}",
        f"AllowedIPs = {ADDR[peer['name']]}/32",
        f"Endpoint = {endpoints[peer['name']]}",
        "PersistentKeepalive = 5",
        "",
    ]
open(sys.argv[3], "w").write("\n".join(lines))
print("\n".join(l for l in lines if not l.startswith("PrivateKey")))

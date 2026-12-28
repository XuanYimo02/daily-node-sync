#!/usr/bin/env python3
"""Generate sub.txt + clash.yaml with a rolling 32-day port window.

v2 (prepared 2026-12-28, not yet pushed): instead of only today's node,
emit yesterday + today + next 30 days, so the client-side url-test group
always contains the currently-live port even if subscription refresh
fails for weeks. Today's node keeps the name vmess-clone-clone so the
existing selection survives the refresh; other days are AUTO-MMDD.
Port rule: port = int("2" + MMDD), Asia/Shanghai.
"""

import base64
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NODE = {'v': '2', 'ps': 'vmess-clone-clone', 'add': '206.237.11.64', 'id': '1d4dde7c-96ca-468d-bd8e-f9c3e192d0f0', 'aid': '0', 'scy': 'auto', 'net': 'ws', 'type': 'none', 'host': '', 'path': '', 'tls': '', 'sni': '', 'alpn': ''}

WINDOW_BEFORE = 1
WINDOW_AFTER = 30


def node_for(day, is_today):
    node = dict(NODE)
    node["port"] = str(int(f"2{day.month:02d}{day.day:02d}"))
    node["ps"] = "vmess-clone-clone" if is_today else f"AUTO-{day.month:02d}{day.day:02d}"
    return node


def clash_proxy(node):
    lines = [
        f"  - name: {node['ps']}",
        "    type: vmess",
        f"    server: {node['add']}",
        f"    port: {node['port']}",
        f"    uuid: {node['id']}",
        "    alterId: 0",
        "    cipher: auto",
        "    udp: true",
        "    network: ws",
        "    ws-opts:",
        f"      path: {node.get('path') or '/'}",
    ]
    if node.get("host"):
        lines += ["      headers:", f"        Host: {node['host']}"]
    return "\n".join(lines)


def main():
    today = datetime.now(ZoneInfo("Asia/Shanghai")).date()
    days = [today + timedelta(days=d) for d in range(-WINDOW_BEFORE, WINDOW_AFTER + 1)]
    nodes = [node_for(day, day == today) for day in days]
    links = [
        "vmess://" + base64.b64encode(json.dumps(n, separators=(",", ":")).encode()).decode()
        for n in nodes
    ]
    subscription = base64.b64encode(("\n".join(links) + "\n").encode()).decode()
    with open("sub.txt", "w") as f:
        f.write(subscription + "\n")
    names = "\n".join(f"      - {n['ps']}" for n in nodes)
    clash = (
        "mixed-port: 7890\nallow-lan: false\nmode: rule\nlog-level: info\n"
        "proxies:\n" + "\n".join(clash_proxy(n) for n in nodes) + "\n"
        "proxy-groups:\n"
        "  - name: PROXY\n"
        "    type: url-test\n"
        "    url: http://www.gstatic.com/generate_204\n"
        "    interval: 300\n"
        "    tolerance: 50\n"
        "    lazy: false\n"
        "    proxies:\n" + names + "\n"
        "rules:\n  - MATCH,PROXY\n"
    )
    with open("clash.yaml", "w") as f:
        f.write(clash)
    print(f"{today} Asia/Shanghai -> {len(nodes)} nodes, today port {nodes[WINDOW_BEFORE]['port']}")


if __name__ == "__main__":
    main()

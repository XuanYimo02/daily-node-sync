#!/usr/bin/env python3
"""Generate sub.txt: a base64 v2ray subscription for a VMess node whose
port changes daily.

Port rule (confirmed 2026-12-01): port = int("2" + MMDD), date taken in
Asia/Shanghai. Examples: 11-30 -> 21130, 12-01 -> 21201.

Only the port changes; every other node field is fixed. Run daily by
.github/workflows/daily.yml (00:05 Asia/Shanghai) and commit sub.txt
back if it changed.
"""

import base64
import json
from datetime import datetime
from zoneinfo import ZoneInfo

NODE = {
    "v": "2",
    "ps": "vmess-clone-clone",
    "add": "206.237.11.64",
    "id": "1d4dde7c-96ca-468d-bd8e-f9c3e192d0f0",
    "aid": "0",
    "scy": "auto",
    "net": "ws",
    "type": "none",
    "host": "",
    "path": "",
    "tls": "",
    "sni": "",
    "alpn": "",
}


def main():
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    port = int(f"2{now.month:02d}{now.day:02d}")
    node = dict(NODE)
    node["port"] = str(port)
    link = "vmess://" + base64.b64encode(
        json.dumps(node, separators=(",", ":")).encode()
    ).decode()
    subscription = base64.b64encode((link + "\n").encode()).decode()
    with open("sub.txt", "w") as f:
        f.write(subscription + "\n")
    print(f"{now:%Y-%m-%d} Asia/Shanghai -> port {port}")


if __name__ == "__main__":
    main()
# verification trigger 2026-12-15

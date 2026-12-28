#!/usr/bin/env python3
"""节点入口连通检查：DNS 解析 + TCP 端口连通 + 延迟。

用法: python3 node_check.py 域名:端口 [域名:端口 ...]
例:   python3 node_check.py example.com:443
只做只读检查，不发任何业务数据。
"""
import socket
import sys
import time


def check(target: str) -> str:
    host, _, port_s = target.rpartition(":")
    if not host or not port_s.isdigit():
        return f"{target}: 格式应为 域名:端口"
    port = int(port_s)
    try:
        ips = sorted({info[4][0] for info in socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)})
    except socket.gaierror as e:
        return f"{target}: DNS 解析失败 {e}"
    start = time.time()
    try:
        with socket.create_connection((host, port), timeout=5):
            ms = int((time.time() - start) * 1000)
        return f"{target}: 通，解析 {', '.join(ips)}，TCP 连接 {ms}ms"
    except OSError as e:
        return f"{target}: 端口不通 {e}（解析 {', '.join(ips)}）"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ok = True
    for target in sys.argv[1:]:
        line = check(target)
        print(line)
        if "通，" not in line:
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

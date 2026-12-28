#!/usr/bin/env python3
"""检查 Markdown 文件里的链接是否还活着。

用法:
    python3 link_check.py 文件.md [文件2.md ...]
    python3 link_check.py 目录        # 递归查目录下所有 .md

只发 HEAD 请求(失败再试 GET),超时 8 秒,不下载正文。
有死链时退出码为 1,全活为 0。
"""
import re
import sys
import urllib.request
import urllib.error
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s)\"'<>，。；、）】（【《》]+")
TIMEOUT = 8


def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files += sorted(path.rglob("*.md"))
        elif path.is_file():
            files.append(path)
        else:
            print(f"跳过不存在的路径: {p}")
    return files


def check(url):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method,
                                     headers={"User-Agent": "link_check/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405):
                continue  # 有些站拒 HEAD,换 GET 再试
            return e.code
        except Exception as e:
            if method == "HEAD":
                continue
            return f"错误: {e.__class__.__name__}"
    return "错误: 无响应"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    seen = {}
    dead = 0
    for f in collect(argv[1:]):
        for url in URL_RE.findall(f.read_text(encoding="utf-8", errors="ignore")):
            url = url.rstrip(".,;")
            if url not in seen:
                seen[url] = check(url)
            status = seen[url]
            ok = isinstance(status, int) and status < 400
            if not ok:
                dead += 1
            print(f"{'活' if ok else '死'} [{status}] {url}  <- {f}")
    print(f"\n共 {len(seen)} 个不同链接,死链 {dead} 处")
    return 1 if dead else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

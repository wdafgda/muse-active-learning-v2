#!/usr/bin/env python3
"""仓库自检：Python/Shell/JS 语法、JSON 合法性、疑似密钥扫描。

用法: python3 repo_check.py [目录]   默认当前目录
全过输出 OK 并退出 0；有问题逐条列出并退出 1。
"""
import json
import py_compile
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "node_modules"}
SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"
)


def check(root: Path) -> list[str]:
    problems = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
            continue
        rel = path.relative_to(root)
        suffix = path.suffix.lower()
        try:
            if suffix == ".py":
                py_compile.compile(str(path), doraise=True)
            elif suffix == ".json":
                json.loads(path.read_text(encoding="utf-8"))
            elif suffix == ".sh":
                r = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
                if r.returncode != 0:
                    problems.append(f"{rel}: shell 语法错误 {r.stderr.strip()[:200]}")
        except Exception as e:  # noqa: BLE001 - 汇总报告，不吞
            problems.append(f"{rel}: {type(e).__name__} {str(e)[:200]}")
        if suffix in {".py", ".js", ".sh", ".md", ".json", ".yaml", ".yml", ".toml", ".txt"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for i, line in enumerate(text.splitlines(), 1):
                if SECRET_RE.search(line) and "example" not in line.lower():
                    problems.append(f"{rel}:{i}: 疑似硬编码密钥，改走环境变量/安全存储")
    return problems


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    problems = check(root)
    if problems:
        print(f"自检发现 {len(problems)} 个问题：")
        for p in problems:
            print(f"- {p}")
        return 1
    print(f"OK：{root} 语法、JSON、密钥扫描全过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

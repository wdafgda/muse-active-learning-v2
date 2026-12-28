#!/usr/bin/env python3
"""生图提示词检查：分段、姿势逐项、身材数字、成年写明。

用法: python3 prompt_lint.py "提示词文本"  或  python3 prompt_lint.py -f prompt.txt
只做提醒不拦截：输出缺项清单，全过输出 OK。
"""
import re
import sys

CHECKS = [
    ("成年写明", r"(成年|adult|\b(1[89]|[2-9]\d)\s*(岁|years?\s*old|yo\b))"),
    ("姿势动作", r"(站|坐|躺|跪|standing|sitting|lying|kneeling)"),
    ("腿部位置", r"(腿|双腿|legs?|feet|脚)"),
    ("手部位置", r"(手|双手|arms?|hands?)"),
    ("场景", r"(在|inside|in a|in the|场景|房间|room|street|街道|酒店|hotel)"),
    ("构图", r"(全身|full[- ]body|半身|特写|close[- ]up|构图)"),
    ("身材数字", r"\d+\s*(cm|kg|厘米|公斤)|\d{2,3}[-/]\d{2,3}[-/]\d{2,3}"),
]

VAGUE_BODY = ["丰满", "纤细", "苗条", "火辣", "性感身材", "curvy", "slim figure"]


def lint(text: str) -> list[str]:
    problems = []
    for name, pattern in CHECKS:
        if not re.search(pattern, text, re.IGNORECASE):
            problems.append(f"缺「{name}」")
    if any(w in text for w in VAGUE_BODY) and not re.search(CHECKS[-1][1], text):
        problems.append("身材只有形容词没有数字，补身高/围度/比例")
    if len(text) < 60:
        problems.append("提示词太短，分段写清人物/服装/姿势/场景/光线/构图")
    return problems


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] == "-f":
        text = open(sys.argv[2], encoding="utf-8").read()
    elif len(sys.argv) >= 2:
        text = " ".join(sys.argv[1:])
    else:
        print(__doc__)
        return 2
    problems = lint(text)
    if problems:
        print("提示词待补：")
        for p in problems:
            print(f"- {p}")
        return 1
    print("OK：分段、姿势、数字、成年都齐了")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

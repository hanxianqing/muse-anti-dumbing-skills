#!/usr/bin/env python3
"""汇报门禁检查示例：分类齐全 / 行数字数达标 / 数字带核查时间 / 转述保留率。

用法:
    python3 check_report.py 草稿.md
    python3 check_report.py 草稿.md --source 原稿.md

退出码 0 = PASS（可发送），1 = FAIL（按输出补完重跑）。
分类标题、阈值、时间正则都是示例，改成你自己的汇报格式。
"""
import re
import sys

# 固定分类标题（示例：三大点格式）。改成你的模板分类。
REQUIRED_SECTIONS = ["数据变化", "做了什么", "下一步"]
MIN_LINES = 12        # 防骨架版：全文最少行数
MIN_CHARS = 400       # 防骨架版：全文最少字数
MIN_RETENTION = 0.8   # 转述保留率下限
# 核查时间标记示例：08:30 / 12-29 / 核查 / 实查 / 旧数 / 未验证
TIME_MARK = re.compile(r"(\d{1,2}:\d{2}|\d{1,2}-\d{1,2}|核查|实查|旧数|未验证)")


def check(text: str, source: str | None) -> list[str]:
    problems = []
    lines = [ln for ln in text.splitlines() if ln.strip()]

    for sec in REQUIRED_SECTIONS:
        if sec not in text:
            problems.append(f"缺分类：「{sec}」未出现（无变化也要写明无变化+上次核查时间）")

    if len(lines) < MIN_LINES:
        problems.append(f"行数 {len(lines)} < {MIN_LINES}，疑似骨架版")
    if len(text) < MIN_CHARS:
        problems.append(f"字数 {len(text)} < {MIN_CHARS}，疑似骨架版")

    # 含数字的行里，至少一部分要带核查时间标记
    num_lines = [ln for ln in lines if re.search(r"\d", ln)]
    if num_lines:
        marked = [ln for ln in num_lines if TIME_MARK.search(ln)]
        if len(marked) < max(1, len(num_lines) // 3):
            problems.append(
                f"含数字行 {len(num_lines)} 行中仅 {len(marked)} 行带核查时间/口径标记，"
                "数字须标来源与核查时间，旧数标日期"
            )

    if source:
        # 粗略保留率：草稿字数 / 原稿字数（只删内部细节时应接近 1）
        ratio = len(text) / max(1, len(source))
        if ratio < MIN_RETENTION:
            problems.append(
                f"转述保留率 {ratio:.0%} < {MIN_RETENTION:.0%}，禁止摘要重写，"
                "保留全部关键数字/对比/差距/卡点/下一步"
            )
    return problems


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    draft_path = args[0]
    source = None
    if "--source" in args:
        with open(args[args.index("--source") + 1], encoding="utf-8") as f:
            source = f.read()
    with open(draft_path, encoding="utf-8") as f:
        text = f.read()

    problems = check(text, source)
    lines = len([ln for ln in text.splitlines() if ln.strip()])
    if problems:
        print(f"FAIL（{lines} 行 / {len(text)} 字）：")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"PASS（{lines} 行 / {len(text)} 字）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

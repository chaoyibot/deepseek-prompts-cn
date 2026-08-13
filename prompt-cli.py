#!/usr/bin/env python3
"""
prompt-cli.py - DeepSeek 中文提示词宝典 命令行搜索工具

用法:
  python prompt-cli.py list          # 列出全部分类
  python prompt-cli.py 周报          # 搜索关键词
  python prompt-cli.py 短视频 --copy # 搜索并复制到剪贴板（Windows）
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

README = Path(__file__).parent / "README.md"


def load_sections() -> dict[str, str]:
    """从 README 解析分类和内容"""
    text = README.read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    current = None
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^## (.+)$", line)
        if m:
            if current and buf:
                sections[current] = "\n".join(buf)
            current = m.group(1)
            buf = [line]
        elif current:
            buf.append(line)
    if current and buf:
        sections[current] = "\n".join(buf)
    return sections


def find_prompts(keyword: str) -> list[str]:
    """按关键词搜索，返回完整提示词块"""
    sections = load_sections()
    results = []
    for title, body in sections.items():
        # 按 ### 子标题切块
        blocks = re.split(r"(?m)^### ", body)
        for block in blocks:
            if not block.strip():
                continue
            if keyword.lower() in block.lower():
                results.append(f"### {block.strip()}\n")
    return results


def copy_to_clipboard(text: str) -> bool:
    try:
        if sys.platform == "win32":
            subprocess.run(["clip"], input=text.encode("utf-16-le"), check=True)
            return True
        subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), check=True)
        return True
    except Exception:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="DeepSeek 中文提示词宝典 CLI")
    parser.add_argument("query", nargs="?", help="搜索关键词，或 list 查看全部分类")
    parser.add_argument("--copy", action="store_true", help="搜索结果复制到剪贴板")
    args = parser.parse_args()

    sections = load_sections()

    if not args.query or args.query == "list":
        print("📚 全部分类：\n")
        for i, title in enumerate(sections, 1):
            print(f"  {i}. {title}")
        print("\n用法: python prompt-cli.py <关键词> [--copy]")
        return 0

    results = find_prompts(args.query)
    if not results:
        print(f"未找到与「{args.query}」相关的提示词")
        return 1

    print(f"🔍 找到 {len(results)} 条与「{args.query}」相关：\n")
    text = "\n".join(results)
    print(text[:3000])
    if len(text) > 3000:
        print(f"\n...（共 {len(text)} 字符，完整内容见 README.md）")

    if args.copy:
        if copy_to_clipboard(text):
            print("\n✅ 已复制到剪贴板")
        else:
            print("\n⚠️ 复制失败（无 clip/xclip），请手动复制")
    return 0


if __name__ == "__main__":
    sys.exit(main())

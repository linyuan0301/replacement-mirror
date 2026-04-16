#!/usr/bin/env python3
"""Replacement Mirror — analyze how replaceable your work is by AI."""

import sys
import argparse

from heuristics import analyze
from renderer import render


def read_interactive() -> str:
    try:
        from rich.prompt import Prompt
        from rich.console import Console

        console = Console()
        console.print(
            "\n[bold cyan]Replacement Mirror[/bold cyan] — 粘贴或输入你的工作描述，"
            "输入 [bold]END[/bold] 结束\n"
        )
    except ImportError:
        print("粘贴或输入你的工作描述，输入 END 结束：")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == 'END':
            break
        lines.append(line)

    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Replacement Mirror: analyze AI replaceability of your work',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python mirror.py '我最近在写测试用例、调 API、做系统架构设计'
  python mirror.py --file input.txt
  python mirror.py                        # 交互模式
""",
    )
    parser.add_argument(
        'text',
        nargs='?',
        help='直接传入描述文本（参数模式）',
    )
    parser.add_argument(
        '--file', '-f',
        metavar='FILE',
        help='从文件读取描述文本',
    )

    args = parser.parse_args()

    if args.file:
        try:
            with open(args.file, encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"错误：找不到文件 {args.file}", file=sys.stderr)
            sys.exit(1)
    elif args.text:
        text = args.text
    else:
        text = read_interactive()

    text = text.strip()
    if not text:
        print("错误：输入为空。", file=sys.stderr)
        sys.exit(1)

    result = analyze(text)
    render(result)


if __name__ == '__main__':
    main()

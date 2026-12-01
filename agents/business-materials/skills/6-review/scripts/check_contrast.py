#!/usr/bin/env python3
"""2 色のコントラスト比を WCAG 2.2 の式で計算する (標準ライブラリのみ)。

使い方: python check_contrast.py "#1a1a1a" "#ffffff" [文字色 背景色 ...]
"""
import re
import sys


def luminance(color):
    value = color.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", value):
        raise ValueError(f"色は #RRGGBB の形で指定します: {color}")
    channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args or len(args) % 2 or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args[:1] in (["-h"], ["--help"]) else 2
    failed = False
    for fg, bg in zip(args[::2], args[1::2]):
        try:
            value = ratio(fg, bg)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
        normal, large = value >= 4.5, value >= 3
        failed = failed or not normal
        shown = int(value * 100) / 100  # 切り上げて合格に見せない
        print(f"{fg} / {bg}: {shown:.2f}:1  通常の文字 {'合格' if normal else '不合格'} / "
              f"大きい文字 {'合格' if large else '不合格'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

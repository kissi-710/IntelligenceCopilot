#!/usr/bin/env python3
"""Markdown の機械的な点検 (標準ライブラリのみ)。

使い方: python check_markdown.py <file.md...>
調べるもの: 見出しの数と階層、閉じていないコードブロック、画像の代替テキスト、相対リンク切れ、表の列数、要確認の残り。
"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


def check(path):
    findings = []
    lines = path.read_text(encoding="utf-8-sig").split("\n")
    start = 0
    if lines and lines[0].strip() == "---":  # 先頭のメタ情報は飛ばす
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    fence, level, h1, columns, marks = None, 0, 0, 0, 0
    for n, raw in enumerate(lines[start:], start + 1):
        line = raw.rstrip()
        m = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if m and m[1][0] == fence[0] and len(m[1]) >= len(fence) and not m[2].strip():
                fence = None
            continue
        if m:
            fence, columns = m[1], 0
            continue
        marks += len(re.findall(r"要確認|要入力|TODO", line))
        h = re.match(r"^(#{1,6})\s+\S", line)
        if h:
            new = len(h[1])
            h1 += new == 1
            if new > level + 1:
                findings.append(f"{n} 行: 見出しの階層が飛んでいます ({level} → {new})")
            level = new
        plain = re.sub(r"`[^`]*`", "", line)  # 行内のコードは対象外
        for image, alt, angled, bare in re.findall(r"(!?)\[([^\]]*)\]\((?:<([^<>]*)>|([^)\s]+))[^)]*\)", plain):
            target = angled or bare  # <> で囲むと空白を含められる
            if not target:
                continue
            if image and not alt.strip():
                findings.append(f"{n} 行: 画像の代替テキストがありません: {target}")
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]+:", target) or target.startswith("#"):
                continue
            if target.startswith(("/", "\\")) or re.match(r"^[a-zA-Z]:", target):
                findings.append(f"{n} 行: 相対パスではありません: {target}")
            elif not (path.parent / unquote(target.split("#")[0])).exists():
                findings.append(f"{n} 行: リンク先がありません: {target}")
        if line.lstrip().startswith("|"):
            cells = len(re.findall(r"(?<!\\)\|", re.sub(r"`[^`]*`", "x", line.strip().strip("|")))) + 1
            if columns and cells != columns:
                findings.append(f"{n} 行: 表の列数が見出し行と違います ({cells} / {columns})")
            columns = columns or cells
        else:
            columns = 0
    if fence:
        findings.append("コードブロックが閉じていません")
    if h1 != 1:
        findings.append(f"見出し 1 (#) は 1 つにします (現在 {h1})")
    if marks:
        findings.append(f"確認が必要な印が残っています: {marks} 件")
    return findings


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()
    total, failed = 0, False
    for f in args.files:
        try:
            findings = check(f)
        except (OSError, UnicodeDecodeError) as e:
            print(f"{f}: 点検できません: {e}", file=sys.stderr)
            failed = True
            continue
        for x in findings:
            print(f"{f.name}: {x}")
        total += len(findings)
    print(f"指摘 {total} 件。表示は未確認です。")
    return 2 if failed else 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

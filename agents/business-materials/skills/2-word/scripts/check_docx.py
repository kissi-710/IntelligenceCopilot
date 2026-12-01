#!/usr/bin/env python3
"""docx の機械的な点検 (標準ライブラリのみ)。

使い方: python check_docx.py <file.docx> [--max-chars 80]
調べるもの: 見出しスタイルと階層、画像の代替テキスト、表の見出し行と結合、空行の連続、長い文、要確認の残り。
改ページや表示の崩れは調べない。表示は別に確認する。
"""
import argparse
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"


def properties(z):
    """文書のプロパティのうち、渡す前に確かめるものを返す。"""
    found = []
    for name, tags in (("docProps/core.xml", ("creator", "lastModifiedBy")), ("docProps/app.xml", ("Company",))):
        if name in z.namelist():
            for el in ET.fromstring(z.read(name)).iter():
                if el.tag.rsplit("}", 1)[-1] in tags and (el.text or "").strip():
                    found.append(el.tag.rsplit("}", 1)[-1])
    return found


def blocks(el):
    """コンテンツ コントロール (sdt) を開いて、子要素を順に返す。"""
    for child in el:
        if child.tag == W + "sdt":
            inner = child.find(W + "sdtContent")
            if inner is not None:
                yield from blocks(inner)
        else:
            yield child


def outline(ppr):
    """段落書式のアウトライン レベル (1 始まり)。本文は None。"""
    el = ppr.find(W + "outlineLvl") if ppr is not None else None
    if el is None:
        return None
    value = int(el.get(W + "val", "9"))
    return value + 1 if value < 9 else None


def style_levels(styles):
    """スタイル ID ごとの見出しレベル。継承元もたどる。"""
    table = {s.get(W + "styleId"): s for s in styles.iter(W + "style")}
    levels = {}
    for sid in table:
        current, seen = sid, set()
        while current in table and current not in seen:
            seen.add(current)
            s = table[current]
            name = s.find(W + "name")
            m = re.match(r"(?i)heading (\d)", name.get(W + "val", "")) if name is not None else None
            level = int(m[1]) if m else outline(s.find(W + "pPr"))
            if level:
                levels[sid] = level
                break
            base = s.find(W + "basedOn")
            current = base.get(W + "val") if base is not None else None
    return levels


def check(path, max_chars):
    findings, notes = [], []
    with zipfile.ZipFile(path) as z:
        levels = style_levels(ET.fromstring(z.read("word/styles.xml"))) if "word/styles.xml" in z.namelist() else {}
        root = ET.fromstring(z.read("word/document.xml"))
        if "word/comments.xml" in z.namelist():
            notes.append("コメントがあります")
        if properties(z):
            notes.append(f"文書のプロパティがあります: {', '.join(properties(z))}")
    if any(True for tag in ("ins", "del") for _ in root.iter(W + tag)):
        notes.append("変更履歴があります")
    if any(True for _ in root.iter(W + "vanish")):
        notes.append("隠し文字があります")
    level, headings, empty, number, paragraphs = 0, 0, 0, 0, 0
    for p in blocks(root.find(W + "body")):
        if p.tag != W + "p":
            empty = 0  # 表などをはさんだ空行は連続とみなさない
            continue
        number += 1
        paragraphs += 1
        text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
        ppr = p.find(W + "pPr")
        style = ppr.find(W + "pStyle") if ppr is not None else None
        new = outline(ppr) or (levels.get(style.get(W + "val")) if style is not None else None)
        if new:
            headings += 1
            if new > level + 1:
                findings.append(f"段落 {number}: 見出しの階層が飛んでいます ({level} → {new}): {text}")
            level = new
        has_object = any(p.find(f".//{W}{tag}") is not None for tag in ("drawing", "br", "sectPr", "pict"))
        empty = empty + 1 if not text and not has_object else 0
        if empty == 2:
            findings.append(f"段落 {number}: 空行が続いています。段落の間隔はスタイルで設定してください")
        if not new:
            for sentence in re.split(r"(?<=[。！？])", text):
                if len(sentence) > max_chars:
                    findings.append(f"段落 {number}: 長い文 ({len(sentence)} 字): {sentence[:30]}…")
    if not headings and paragraphs > 10:
        findings.append("見出しスタイルが使われていません")
    for d in root.iter(WP + "docPr"):
        descr = d.get("descr", "").strip()
        if not descr:
            findings.append(f"代替テキストがありません: {d.get('name', '図')}")
        elif re.match(r"(?i)^[^\n]*\.(png|jpe?g|gif|bmp|tiff?|svg|emf|wmf|webp)$", descr):
            findings.append(f"代替テキストがファイル名のままです: {descr}")
    for i, tbl in enumerate(root.iter(W + "tbl"), 1):
        first = tbl.find(W + "tr")
        if first is not None and first.find(f"{W}trPr/{W}tblHeader") is None:
            findings.append(f"表 {i}: 1 行目が見出し行に設定されていません")
        if tbl.find(f".//{W}gridSpan") is not None or tbl.find(f".//{W}vMerge") is not None:
            findings.append(f"表 {i}: 結合セルがあります")
    all_text = "".join(t.text or "" for t in root.iter(W + "t"))
    marks = re.findall(r"要確認|要入力|TODO", all_text)
    if marks:
        findings.append(f"確認が必要な印が残っています: {len(marks)} 件")
    if "サンプル" in all_text:
        notes.append("「サンプル」の表示があります (見本の値なら残す)")
    return findings, notes


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--max-chars", type=int, default=80)
    args = ap.parse_args()
    try:
        findings, notes = check(args.file, args.max_chars)
    except (OSError, KeyError, ValueError, AttributeError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"点検できません: {e}", file=sys.stderr)
        return 2
    for f in findings:
        print(f)
    for note in notes:
        print(f"参考: {note}")
    print(f"指摘 {len(findings)} 件。改ページと表示は未確認です。")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

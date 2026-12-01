#!/usr/bin/env python3
"""pptx の機械的な点検 (標準ライブラリのみ)。

使い方: python check_pptx.py <file.pptx> [--min-pt 18] [--min-note-pt 10]
調べるもの: タイトルの欠落と重複、小さい文字、代替テキスト、スライド外の要素、空の枠、要確認の残り。
レイアウトから継承する位置と文字サイズ、文字のはみ出しは調べない。表示は別に確認する。
"""
import argparse
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
FILE_NAME = re.compile(r"(?i)^(image\d*|[^\n]*\.(png|jpe?g|gif|bmp|tiff?|svg|emf|wmf|webp))$")


def properties(z):
    """文書のプロパティのうち、渡す前に確かめるものを返す。"""
    found = []
    for name, tags in (("docProps/core.xml", ("creator", "lastModifiedBy")), ("docProps/app.xml", ("Company",))):
        if name in z.namelist():
            for el in ET.fromstring(z.read(name)).iter():
                if el.tag.rsplit("}", 1)[-1] in tags and (el.text or "").strip():
                    found.append(el.tag.rsplit("}", 1)[-1])
    return found


def small_text(root, min_pt, min_note_pt):
    """段落ごとに文字サイズを調べる。出典と注記は小さい下限を使う。"""
    footer = set()
    for sp in root.iter(P + "sp"):
        ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
        if ph is not None and ph.get("type") in ("dt", "ftr", "sldNum"):
            footer.update(sp.iter(A + "p"))
    small = set()
    for para in root.iter(A + "p"):
        text = "".join(t.text or "" for t in para.iter(A + "t")).strip()
        limit = min_note_pt if para in footer or re.match(r"(出典|注|※|Source)", text) else min_pt
        for tag in ("rPr", "defRPr"):
            small.update(int(e.get("sz")) / 100 for e in para.iter(A + tag)
                         if e.get("sz") and int(e.get("sz")) / 100 < limit)
    for style in root.iter(A + "lstStyle"):
        small.update(int(e.get("sz")) / 100 for e in style.iter(A + "defRPr")
                     if e.get("sz") and int(e.get("sz")) / 100 < min_pt)
    return sorted(small)


def check(path, min_pt, min_note_pt):
    findings, notes = [], []
    with zipfile.ZipFile(path) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))}
        size = pres.find(P + "sldSz")
        width, height = int(size.get("cx")), int(size.get("cy"))
        titles = {}
        for i, s in enumerate(pres.iter(P + "sldId"), 1):
            t = targets[s.get(R + "id")]
            name = t.lstrip("/") if t.startswith("/") else posixpath.normpath("ppt/" + t)
            root = ET.fromstring(z.read(name))
            if root.get("show") == "0":
                notes.append(f"スライド {i}: 非表示のスライドです")
            title = ""
            for sp in root.iter(P + "sp"):
                ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
                text = "".join(x.text or "" for x in sp.iter(A + "t")).strip()
                if ph is not None and ph.get("type") in ("title", "ctrTitle"):
                    title += text
                elif ph is not None and not text and ph.get("type") not in ("dt", "ftr", "sldNum"):
                    findings.append((i, "空の枠があります"))
            if not title:
                findings.append((i, "タイトル (タイトル用の枠の文字) がありません"))
            elif title in titles:
                findings.append((i, f"タイトルがスライド {titles[title]} と同じです: {title}"))
            else:
                titles[title] = i
            small = small_text(root, min_pt, min_note_pt)
            if small:
                findings.append((i, f"下限より小さい文字があります (pt): {small}"))
            top = root.find(f"{P}cSld/{P}spTree")
            for tag in ("pic", "graphicFrame", "grpSp", "cxnSp", "sp"):
                for el in root.iter(P + tag):
                    prop = next((c for c in el.iter(P + "cNvPr")), None)
                    label = prop.get("name", tag) if prop is not None else tag
                    if tag in ("pic", "graphicFrame") and el.find(f".//{A}tbl") is None:
                        descr = prop.get("descr", "").strip() if prop is not None else ""
                        if not descr:
                            findings.append((i, f"代替テキストがありません: {label}"))
                        elif FILE_NAME.match(descr):
                            findings.append((i, f"代替テキストがファイル名のままです: {label} ({descr})"))
                    # 直下の座標だけを見る (グループ内の座標は別の座標系)
                    if el not in list(top):
                        continue
                    for path_ in (f"{P}spPr/{A}xfrm", f"{P}xfrm", f"{P}grpSpPr/{A}xfrm"):
                        xfrm = el.find(path_)
                        if xfrm is not None:
                            break
                    if xfrm is None:
                        continue
                    off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
                    if off is None or ext is None:
                        continue
                    x, y = int(off.get("x")), int(off.get("y"))
                    if x < 0 or y < 0 or x + int(ext.get("cx")) > width or y + int(ext.get("cy")) > height:
                        findings.append((i, f"スライドの外にはみ出しています: {label}"))
            all_text = "".join(x.text or "" for x in root.iter(A + "t"))
            marks = re.findall(r"要確認|要入力|TODO", all_text)
            if marks:
                findings.append((i, f"確認が必要な印が残っています: {len(marks)} 件"))
            if "サンプル" in all_text:
                notes.append(f"スライド {i}: 「サンプル」の表示があります (見本の値なら残す)")
        if any(n.startswith("ppt/notesSlides/") and n.endswith(".xml") for n in z.namelist()):
            notes.append("発表者ノートの部品があります。内容を確認してください")
        if any(n.startswith("ppt/comments/") for n in z.namelist()):
            notes.append("コメントがあります")
        if properties(z):
            notes.append(f"文書のプロパティがあります: {', '.join(properties(z))}")
    return findings, notes


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--min-pt", type=float, default=18)
    ap.add_argument("--min-note-pt", type=float, default=10)
    args = ap.parse_args()
    try:
        findings, notes = check(args.file, args.min_pt, args.min_note_pt)
    except (OSError, KeyError, ValueError, AttributeError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"点検できません: {e}", file=sys.stderr)
        return 2
    for slide, message in findings:
        print(f"スライド {slide}: {message}")
    for note in notes:
        print(f"参考: {note}")
    print(f"指摘 {len(findings)} 件。はみ出し、重なり、継承した書式は未確認です。")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

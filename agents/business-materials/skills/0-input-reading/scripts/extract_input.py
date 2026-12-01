#!/usr/bin/env python3
"""入力ファイルの本文と表を Markdown として読み出す (標準ライブラリのみ。PDF は pypdf などが必要)。

使い方: python extract_input.py <ファイル...> [--out 出力.md]
図の中身、配置、書式は抽出しない。結果は元のファイルと照合すること。
"""
import argparse
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
MAX_PART = 50 * 1024 * 1024  # 展開後が極端に大きい部品は読まない
MAX_ROWS = 500


def part(z, name):
    if z.getinfo(name).file_size > MAX_PART:
        raise ValueError(f"{name} が大きすぎます")
    return ET.fromstring(z.read(name))


def rels(z, name):
    """部品の関係 ID から参照先のパスを引く表を返す。"""
    base, file = posixpath.split(name)
    path = posixpath.join(base, "_rels", file + ".rels")
    if path not in z.namelist():
        return {}
    out = {}
    for r in part(z, path):
        target = r.get("Target", "")
        full = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(base, target))
        out[r.get("Id")] = (r.get("Type", ""), full)
    return out


def md_table(rows):
    if not rows:
        return []
    width = max(len(r) for r in rows)
    rows = [[c.replace("|", "\\|").replace("\n", " ") for c in r] + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return lines + [""]


def blocks(el):
    """コンテンツ コントロール (sdt) などの入れ物を開いて、子要素を順に返す。"""
    for child in el:
        if child.tag in (W + "sdt", W + "customXml", W + "smartTag"):
            inner = child.find(W + "sdtContent") if child.tag == W + "sdt" else child
            if inner is not None:
                yield from blocks(inner)
        else:
            yield child


def runs_text(el):
    """段落の文字を返す。互換用の複製 (mc:Fallback) は読まない。"""
    if el.tag == MC + "Fallback":
        return ""
    if el.tag == W + "t":
        return el.text or ""
    if el.tag == W + "tab" and not len(el.attrib):
        return "\t"
    inner = "".join(runs_text(c) for c in el)
    return inner + " " if el.tag == W + "p" else inner


def docx(z):
    names, listed = {}, set()
    if "word/styles.xml" in z.namelist():
        for s in part(z, "word/styles.xml").iter(W + "style"):
            n = s.find(W + "name")
            if n is not None:
                names[s.get(W + "styleId")] = n.get(W + "val", "")
            if s.find(f"{W}pPr/{W}numPr") is not None:
                listed.add(s.get(W + "styleId"))
    out = []
    for el in blocks(part(z, "word/document.xml").find(W + "body")):
        if el.tag == W + "p":
            line = runs_text(el).strip()
            if not line:
                continue
            style = el.find(f"{W}pPr/{W}pStyle")
            sid = style.get(W + "val") if style is not None else None
            name = names.get(sid, "")
            m = re.match(r"(?i)heading (\d)", name)
            if m:
                line = "#" * (int(m[1]) + 1) + " " + line
            elif el.find(f"{W}pPr/{W}numPr") is not None or sid in listed or name.lower().startswith("list "):
                line = "- " + line
            out += [line, ""]
        elif el.tag == W + "tbl":
            out += md_table([[" ".join(runs_text(p).strip() for p in blocks(c) if p.tag != W + "tcPr").strip()
                              for c in blocks(tr) if c.tag == W + "tc"]
                             for tr in blocks(el) if tr.tag == W + "tr"])
    return out


def slide_text(root):
    out = []
    for body in root.iter():
        if body.tag.endswith("}txBody") and not body.tag.startswith(A):
            for p in body.findall(A + "p"):
                line = "".join(t.text or "" for t in p.iter(A + "t")).strip()
                if line:
                    out.append("- " + line)
    for tbl in root.iter(A + "tbl"):
        out.append("")
        out += md_table([["".join(t.text or "" for t in c.iter(A + "t")) for c in tr.findall(A + "tc")]
                         for tr in tbl.findall(A + "tr")])
    return out


def pptx(z):
    pres = "ppt/presentation.xml"
    table = rels(z, pres)
    out = []
    ids = [s.get(R + "id") for s in part(z, pres).iter() if s.tag.endswith("}sldId")]
    for i, rid in enumerate(ids, 1):
        name = table[rid][1]
        root = part(z, name)
        hidden = " (非表示)" if root.get("show") == "0" else ""
        out += [f"## スライド {i}{hidden}", ""] + slide_text(root) + [""]
        for kind, target in rels(z, name).values():
            if kind.endswith("/notesSlide"):
                # ノート本文の枠だけを読む (スライド番号などの枠は除く)
                notes = []
                for sp in part(z, target).iter(P + "sp"):
                    ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
                    if ph is not None and ph.get("type") == "body":
                        notes += slide_text(sp)
                if notes:
                    out += ["ノート:"] + notes + [""]
    return out


def xlsx(z):
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in part(z, "xl/sharedStrings.xml").findall(S + "si"):
            # ふりがな (rPh) は本文に含めない
            runs = si.findall(S + "t") + si.findall(f"{S}r/{S}t")
            shared.append("".join(t.text or "" for t in runs))
    book = "xl/workbook.xml"
    table = rels(z, book)
    out = []
    for sheet in part(z, book).iter(S + "sheet"):
        state = sheet.get("state")
        hidden = " (非表示)" if state in ("hidden", "veryHidden") else ""
        out += [f"## シート: {sheet.get('name')}{hidden}", ""]
        count = 0
        root = part(z, table[sheet.get(R + "id")][1])
        columns = [f"{c.get('min')}〜{c.get('max')}" for c in root.iter(S + "col") if c.get("hidden") in ("1", "true")]
        if columns:
            out.append(f"非表示の列 (A 列を 1 とした番号): {', '.join(columns)}")
        for row in root.iter(S + "row"):
            cells = []
            for c in row.findall(S + "c"):
                v = c.findtext(S + "v")
                f = c.findtext(S + "f")
                kind = c.get("t")
                if kind == "s" and v is not None:
                    v = shared[int(v)]
                elif kind == "inlineStr":
                    v = "".join(t.text or "" for t in c.iter(S + "t"))
                formula = c.find(S + "f")
                if formula is not None:
                    shown = f"={f}" if f else "数式 (上のセルと共有)"
                    v = f"{v if v is not None else '(結果なし)'} [{shown}]"
                if v not in (None, ""):
                    cells.append(f"{c.get('r', '?')}: {v}")
            if cells:
                count += 1
                if count > MAX_ROWS:
                    out.append(f"(以降を省略。{MAX_ROWS} 行まで)")
                    break
                mark = "(非表示の行) " if row.get("hidden") in ("1", "true") else ""
                out.append("- " + mark + " / ".join(cells).replace("\n", " "))
        out.append("")
    out.append("日付は連番の数値で表示されることがあります。")
    return out


def pdf(path):
    try:
        from pypdf import PdfReader

        def read():
            return [p.extract_text() or "" for p in PdfReader(str(path)).pages]
    except ImportError:
        try:
            import pdfplumber
        except ImportError:
            raise ValueError("PDF を読むには pypdf か pdfplumber が必要です")

        def read():
            with pdfplumber.open(str(path)) as doc:
                return [p.extract_text() or "" for p in doc.pages]
    try:
        pages = read()
    except Exception as e:  # ライブラリごとに例外の型が違う
        raise ValueError(f"PDF を読めません: {type(e).__name__}: {e}")
    out = []
    for i, t in enumerate(pages, 1):
        out += [f"## {i} ページ", "", t.strip() or "(文字を抽出できません。画像の可能性があります)", ""]
    return out


def extract(path):
    ext = path.suffix.lower()
    if ext in (".md", ".txt", ".csv", ".tsv"):
        data = path.read_bytes()
        for enc in ("utf-8-sig", "cp932"):
            try:
                return data.decode(enc).splitlines()
            except UnicodeDecodeError:
                pass
        raise ValueError("文字コードを判定できません")
    if ext == ".pdf":
        return pdf(path)
    readers = {".docx": docx, ".docm": docx, ".pptx": pptx, ".pptm": pptx, ".xlsx": xlsx, ".xlsm": xlsx}
    if ext not in readers:
        raise ValueError(f"未対応の形式です: {ext}")
    with zipfile.ZipFile(path) as z:
        return readers[ext](z)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    out, failed = [], False
    for f in args.files:
        out += [f"# 入力: {f.name}", ""]
        try:
            out += extract(f)
        except (OSError, ValueError, KeyError, IndexError, zipfile.BadZipFile, ET.ParseError) as e:
            out.append(f"読み取り失敗: {e}")
            failed = True
        out.append("")
    text = "\n".join(out)
    if args.out:
        if args.out.exists():
            print(f"出力先が既にあります: {args.out}", file=sys.stderr)
            return 2
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

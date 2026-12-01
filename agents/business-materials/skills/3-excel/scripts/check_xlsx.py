#!/usr/bin/env python3
"""xlsx の機械的な点検 (標準ライブラリのみ)。

使い方: python check_xlsx.py <file.xlsx> [--report 紙面のシート名]
紙面のシートは指定がなければ先頭。名前に「データ」か data を含むシートはデータ用として調べる。
調べるもの: エラー値、計算結果のない数式、印刷範囲とページ設定、データシートの結合と文字列の数値、要確認の残り。
数式の再計算と表示は調べない。
"""
import argparse
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
NUMBER_TEXT = re.compile(r"^\s*[¥￥$]?[-+▲△]?\d{1,3}(,?\d{3})*(\.\d+)?\s*(円|%|％|件|人|千円|百万円)?\s*$")


def properties(z):
    """文書のプロパティのうち、渡す前に確かめるものを返す。"""
    found = []
    for name, tags in (("docProps/core.xml", ("creator", "lastModifiedBy")), ("docProps/app.xml", ("Company",))):
        if name in z.namelist():
            for el in ET.fromstring(z.read(name)).iter():
                if el.tag.rsplit("}", 1)[-1] in tags and (el.text or "").strip():
                    found.append(el.tag.rsplit("}", 1)[-1])
    return found


def check(path, report):
    findings, notes = [], []
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(S + "si"):
                shared.append("".join(t.text or "" for t in si.findall(S + "t") + si.findall(f"{S}r/{S}t")))
        book = ET.fromstring(z.read("xl/workbook.xml"))
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sheets = list(book.iter(S + "sheet"))
        names = [s.get("name") for s in sheets]
        report = report or names[0]
        if report not in names:
            raise ValueError(f"シートがありません: {report}")
        areas = {int(d.get("localSheetId", -1)) for d in book.iter(S + "definedName")
                 if d.get("name") == "_xlnm.Print_Area"}
        for d in book.iter(S + "definedName"):
            if "#REF!" in (d.text or ""):
                findings.append(f"名前の定義が壊れています: {d.get('name')}")
        if any(re.match(r"xl/(comments|threadedComments)", n) for n in z.namelist()):
            notes.append("コメントがあります")
        if properties(z):
            notes.append(f"文書のプロパティがあります: {', '.join(properties(z))}")
        for index, sheet in enumerate(sheets):
            name = sheet.get("name")
            if sheet.get("state") in ("hidden", "veryHidden"):
                notes.append(f"{name}: 非表示のシートです")
            t = targets[sheet.get(R + "id")]
            part = t.lstrip("/") if t.startswith("/") else posixpath.normpath("xl/" + t)
            root = ET.fromstring(z.read(part))
            is_data = "データ" in name or "data" in name.lower()
            text_numbers, no_result, marks, sample = [], [], 0, False
            if any(e.get("hidden") in ("1", "true") for tag in ("row", "col") for e in root.iter(S + tag)):
                notes.append(f"{name}: 非表示の行または列があります")
            for c in root.iter(S + "c"):
                ref, kind = c.get("r", "?"), c.get("t")
                v = c.findtext(S + "v")
                formula = c.find(S + "f")
                if kind == "e":
                    findings.append(f"{name}!{ref}: エラー値 {v}")
                # t="str" の空文字は、計算結果が空の数式
                if formula is not None and (v is None or (v == "" and kind != "str")):
                    no_result.append(ref)
                if formula is not None and "#REF!" in (formula.text or ""):
                    findings.append(f"{name}!{ref}: 数式の参照が壊れています")
                text = None
                if kind == "s" and v is not None:
                    text = shared[int(v)]
                elif kind == "inlineStr":
                    text = "".join(x.text or "" for x in c.iter(S + "t"))
                if text:
                    marks += len(re.findall(r"要確認|要入力|TODO", text))
                    sample = sample or "サンプル" in text
                    # 0 で始まる番号は、文字列にするのが正しい
                    if is_data and NUMBER_TEXT.match(text) and not re.match(r"\s*0\d", text):
                        text_numbers.append(ref)
            if no_result:
                findings.append(f"{name}: 計算結果が未保存の数式 {len(no_result)} 件 (例 {no_result[:5]})。再計算が必要です")
            if text_numbers:
                findings.append(f"{name}: 文字列になっている数値 {len(text_numbers)} 件 (例 {text_numbers[:5]})")
            if is_data and root.find(S + "mergeCells") is not None:
                findings.append(f"{name}: データ用のシートに結合セルがあります")
            if marks:
                findings.append(f"{name}: 確認が必要な印が残っています: {marks} 件")
            if sample:
                notes.append(f"{name}: 「サンプル」の表示があります (見本の値なら残す)")
            if name == report:
                if index not in areas:
                    findings.append(f"{name}: 印刷範囲がありません")
                setup = root.find(S + "pageSetup")
                if setup is None:
                    findings.append(f"{name}: 用紙と向きの設定がありません")
                fit = root.find(f"{S}sheetPr/{S}pageSetUpPr")
                if fit is None or fit.get("fitToPage") not in ("1", "true"):
                    findings.append(f"{name}: ページ幅に合わせる設定がありません (改ページを確認してください)")
    return findings, notes


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--report")
    args = ap.parse_args()
    try:
        findings, notes = check(args.file, args.report)
    except (OSError, KeyError, ValueError, IndexError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"点検できません: {e}", file=sys.stderr)
        return 2
    for f in findings:
        print(f)
    for note in notes:
        print(f"参考: {note}")
    print(f"指摘 {len(findings)} 件。数式の正しさと表示は未確認です。")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

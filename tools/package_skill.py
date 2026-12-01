#!/usr/bin/env python3
"""
検証済みのスキルフォルダを Agent Builder 用に ZIP 化する。

梱包の前に tools/validate_skill.py で合格していることを確認すること。
SKILL.md が ZIP 直下に来る構成 (フォルダ名/SKILL.md) で固める。

このリポジトリでは ZIP を直接送れないため、`--pptx` を付けると
`<名前>.zip.pptx` として出力する (CLAUDE.md の社内ルール)。受け取り側で
拡張子 `.pptx` を外して展開する。

Usage:
    python tools/package_skill.py skills/0-spec-driven-development
    python tools/package_skill.py skills/0-spec-driven-development --version 1.0 --pptx
    python tools/package_skill.py --all skills --pptx       # 全スキルを一括梱包

出力先は dist/ (リポジトリ直下)。
"""

import argparse
import sys
import zipfile
from pathlib import Path

EXCLUDE_NAMES = {".DS_Store", "__pycache__", ".git"}
EXCLUDE_SUFFIXES = {".pyc"}
MAX_PACKAGE_MB = 50


def should_exclude(path: Path) -> bool:
    return path.name in EXCLUDE_NAMES or path.suffix in EXCLUDE_SUFFIXES


def package(skill_dir: Path, out_dir: Path, version: str, pptx: bool) -> tuple[Path, float]:
    skill_name = skill_dir.name
    suffix = ".zip.pptx" if pptx else ".zip"
    out_path = out_dir / f"{skill_name}-v{version}{suffix}"
    out_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_dir() or should_exclude(path):
                continue
            arcname = Path(skill_name) / path.relative_to(skill_dir)
            zf.write(path, arcname)

    return out_path, out_path.stat().st_size / 1024 / 1024


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="スキルフォルダ、または --all のとき skills/ ルート")
    ap.add_argument("--all", action="store_true", help="skills/ 直下の全スキルを梱包")
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--pptx", action="store_true", help="<名前>.zip.pptx として出力")
    args = ap.parse_args()

    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"ERROR: フォルダではありません: {target}")
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    out_dir = repo_root / "dist"

    if args.all:
        skill_dirs = sorted(
            p for p in target.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
        )
        if not skill_dirs:
            print(f"ERROR: {target} 直下に SKILL.md を持つスキルがありません")
            return 1
    else:
        if not (target / "SKILL.md").exists():
            print(f"ERROR: {target} に SKILL.md が見つかりません")
            return 1
        skill_dirs = [target]

    failed = False
    for d in skill_dirs:
        out_path, size_mb = package(d, out_dir, args.version, args.pptx)
        print(f"作成: {out_path.relative_to(repo_root)} ({size_mb:.2f}MB)")
        if size_mb > MAX_PACKAGE_MB:
            print(f"  警告: {MAX_PACKAGE_MB}MB の上限を超えています")
            failed = True

    print()
    print("次のステップ: Agent Builder > Build タブ > Skills > Add skill > Upload")
    if args.pptx:
        print("送付前: 受け取り側で拡張子 .pptx を外して .zip に戻し、展開する")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

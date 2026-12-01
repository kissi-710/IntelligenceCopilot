#!/usr/bin/env python3
"""
スキルを Microsoft 365 Copilot の宣言型エージェント制約に照らして検証する。

このリポジトリの skills/ を Copilot へ載せる前の品質ゲート。公式ドキュメントで
確認済みの制約 (CLAUDE.md 参照) を自動チェックする。外部依存なし。

Usage:
    python tools/validate_skill.py skills/0-spec-driven-development   # 1 スキル
    python tools/validate_skill.py --all skills                       # 全スキル + エージェント全体

Exit code:
    0 = 全チェック合格 (警告は合格扱い)
    1 = 1 件以上のエラー、または使い方の誤り
"""

import re
import sys
from pathlib import Path

# --- スキル単体の制約 (公式ドキュメントで確認済み。出典は CLAUDE.md) ---
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_SKILL_MD_CHARS = 20000          # SKILL.md 本文 2 万字未満
MAX_SKILL_MD_LINES = 500            # 推奨 (超過は警告)
MAX_FILE_BYTES = 25 * 1024 * 1024   # 1 ファイル 25MB (Agent Builder)
MAX_PACKAGE_BYTES = 50 * 1024 * 1024  # ZIP 50MB (Agent Builder)
MAX_DIR_DEPTH = 3                   # フォルダ階層 深さ 3 まで

# --- エージェント全体の制約 ---
MAX_SKILLS = 8                      # エージェントあたり 8 スキル
MAX_TOTAL_FILES = 350              # 全スキル合計 350 ファイル
MAX_INSTRUCTIONS_CHARS = 8000      # 指示欄 (AGENT.md の貼り先) 8,000 字


class Result:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_frontmatter(text: str) -> dict:
    """ごく単純な YAML フロントマター解析 (外部依存を避けるための簡易実装)。"""
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    raw_fm = parts[1]
    fm: dict = {}
    key = None
    for line in raw_fm.splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            # metadata のネストした値などはざっくり文字列として連結
            if key:
                fm[key] = (fm.get(key, "") + " " + line.strip()).strip()
            continue
        if ":" in line:
            k, _, v = line.partition(":")
            key = k.strip()
            fm[key] = v.strip().strip('"').strip("'")
    return fm


def check_frontmatter(fm: dict, dir_name: str, result: Result) -> None:
    name = fm.get("name", "")
    description = fm.get("description", "")

    if not name:
        result.error("frontmatter: `name` がありません (必須)")
    else:
        if len(name) > MAX_NAME_LEN:
            result.error(f"name: {len(name)} 字 (最大 {MAX_NAME_LEN} 字)")
        if not NAME_RE.match(name):
            result.error(
                "name: 小文字英数字とハイフンのみ・先頭末尾と連続ハイフン禁止、の規則に違反"
            )
        if name != dir_name:
            result.error(f"name: `{name}` が親フォルダ名 `{dir_name}` と一致しません")

    if not description:
        result.error("frontmatter: `description` がありません (必須)")
    elif len(description) > MAX_DESC_LEN:
        result.error(f"description: {len(description)} 字 (最大 {MAX_DESC_LEN} 字)")
    elif len(description) < 20:
        result.warn("description: 短すぎる可能性。何をするか+いつ使うかを明記してください")


def check_skill_md_body(skill_md: Path, result: Result) -> None:
    text = skill_md.read_text(encoding="utf-8")
    chars = len(text)
    lines = text.count("\n") + 1
    if chars >= MAX_SKILL_MD_CHARS:
        result.error(f"SKILL.md: {chars} 字 (上限 {MAX_SKILL_MD_CHARS} 字未満を超過)")
    if lines > MAX_SKILL_MD_LINES:
        result.warn(
            f"SKILL.md: {lines} 行 (推奨 {MAX_SKILL_MD_LINES} 行超。references/ への分割を検討)"
        )


def check_structure(skill_dir: Path, result: Result) -> int:
    """フォルダ階層・ファイルサイズ・合計サイズを検査し、ファイル数を返す。"""
    max_depth = 0
    total = 0
    file_count = 0
    for path in skill_dir.rglob("*"):
        if not path.is_file():
            continue
        file_count += 1
        rel = path.relative_to(skill_dir)
        max_depth = max(max_depth, len(rel.parts))
        size = path.stat().st_size
        total += size
        if size > MAX_FILE_BYTES:
            result.error(
                f"ファイルサイズ超過: {rel} ({size / 1024 / 1024:.1f}MB, 上限 25MB)"
            )
    if max_depth > MAX_DIR_DEPTH:
        result.error(f"フォルダ階層: {max_depth} 階層 (上限 {MAX_DIR_DEPTH})")
    if total > MAX_PACKAGE_BYTES:
        result.error(f"合計サイズ超過: {total / 1024 / 1024:.1f}MB (上限 50MB)")
    return file_count


def check_links(skill_md: Path, skill_dir: Path, result: Result) -> None:
    """SKILL.md 本文の相対パスリンク (.md) が実在するか確認する。"""
    text = skill_md.read_text(encoding="utf-8")
    for match in re.finditer(r"\]\(([^)]+\.md)\)", text):
        rel = match.group(1)
        if rel.startswith("http"):
            continue
        if not (skill_dir / rel).resolve().exists():
            result.error(f"リンク先が存在しません: {rel}")


def validate_one(skill_dir: Path, result: Result) -> int:
    """1 スキルを検証し、ファイル数を返す。SKILL.md 不在はエラー。"""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        result.error(f"{skill_dir.name}: SKILL.md がありません")
        return 0
    text = skill_md.read_text(encoding="utf-8")
    check_frontmatter(parse_frontmatter(text), skill_dir.name, result)
    check_skill_md_body(skill_md, result)
    check_links(skill_md, skill_dir, result)
    return check_structure(skill_dir, result)


def report(title: str, result: Result) -> None:
    print(f"検証対象: {title}")
    if result.errors:
        print(f"✗ エラー {len(result.errors)} 件:")
        for e in result.errors:
            print(f"  - {e}")
    else:
        print("✓ エラーなし")
    if result.warnings:
        print(f"⚠ 警告 {len(result.warnings)} 件:")
        for w in result.warnings:
            print(f"  - {w}")
    print("合格" if result.ok else "不合格: 上記エラーを修正してください")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    args = sys.argv[1:]
    all_mode = "--all" in args
    args = [a for a in args if a != "--all"]
    if len(args) != 1:
        print(__doc__)
        return 1

    target = Path(args[0]).resolve()
    if not target.is_dir():
        print(f"ERROR: フォルダではありません: {target}")
        return 1

    if not all_mode:
        result = Result()
        validate_one(target, result)
        report(str(target), result)
        return 0 if result.ok else 1

    # --all: skills/ 直下の各スキル + エージェント全体の制約
    skill_dirs = sorted(p for p in target.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skill_dirs:
        print(f"ERROR: {target} 直下に SKILL.md を持つスキルがありません")
        return 1

    result = Result()
    total_files = 0
    for d in skill_dirs:
        total_files += validate_one(d, result)

    if len(skill_dirs) > MAX_SKILLS:
        result.error(f"スキル数: {len(skill_dirs)} 個 (上限 {MAX_SKILLS})")
    if total_files > MAX_TOTAL_FILES:
        result.error(f"合計ファイル数: {total_files} (上限 {MAX_TOTAL_FILES})")
    else:
        result.warn(f"合計ファイル数: {total_files} / {MAX_TOTAL_FILES}")

    agent_md = target.parent / "AGENT.md"
    if agent_md.exists():
        chars = len(agent_md.read_text(encoding="utf-8"))
        if chars > MAX_INSTRUCTIONS_CHARS:
            result.error(f"AGENT.md: {chars} 字 (指示欄上限 {MAX_INSTRUCTIONS_CHARS} 字を超過)")
        else:
            result.warn(f"AGENT.md: {chars} / {MAX_INSTRUCTIONS_CHARS} 字")
    else:
        result.warn("AGENT.md が隣にありません (指示欄の字数を検査できません)")

    report(f"{len(skill_dirs)} スキル (エージェント全体)", result)
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
無料版 Microsoft 365 Copilot Chat の Agent Builder 用に、貼り付け一式を生成する。

Agent Builder (無料の Copilot Chat) はスキル ZIP ではなく「指示 (Instructions) 欄 +
ナレッジ (Knowledge) ファイル」で動く。このスクリプトは正の文書から配布一式を組む:

    AGENT.md                         -> dist/m365-copilot-agent/instructions.txt
    skills/<name>/SKILL.md + references/*  -> dist/m365-copilot-agent/knowledge/skill_<name>.txt
    (作成手順を書いた README.txt も生成)

.txt にするのは、Agent Builder のファイル添付が .md をそのまま受け付けない場合が
あるため。中身は Markdown のまま、拡張子だけ txt にする。

生成物なので手で直さない。正 (AGENT.md / skills/) を直して再実行する。

Usage:
    python tools/build_m365_package.py
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "dist" / "m365-copilot-agent"
MAX_INSTRUCTIONS = 8000  # 指示欄の上限 (字)


def build_instructions() -> int:
    """AGENT.md を instructions.txt として書き出し、字数を返す。"""
    agent_md = REPO / "AGENT.md"
    text = agent_md.read_text(encoding="utf-8")
    (OUT / "instructions.txt").write_text(text, encoding="utf-8")
    return len(text)


def build_knowledge() -> list[tuple[str, int]]:
    """各スキルを 1 つの .txt に平坦化する。(ファイル名, 字数) の一覧を返す。"""
    kb = OUT / "knowledge"
    kb.mkdir(parents=True, exist_ok=True)
    results: list[tuple[str, int]] = []

    skills = sorted(
        p for p in (REPO / "skills").iterdir()
        if p.is_dir() and (p / "SKILL.md").exists()
    )
    for skill in skills:
        parts = [f"# スキル: {skill.name}\n"]
        parts.append("## SKILL.md\n\n" + (skill / "SKILL.md").read_text(encoding="utf-8"))
        refs = sorted((skill / "references").rglob("*.md")) if (skill / "references").is_dir() else []
        for ref in refs:
            rel = ref.relative_to(skill).as_posix()
            parts.append(f"\n\n## {rel}\n\n" + ref.read_text(encoding="utf-8"))
        body = "\n".join(parts)
        out_name = f"skill_{skill.name}.txt"
        (kb / out_name).write_text(body, encoding="utf-8")
        results.append((out_name, len(body)))
    return results


def build_readme(instr_chars: int, knowledge: list[tuple[str, int]]) -> None:
    lines = [
        "# 無料版 M365 Copilot Chat 用 配布一式 (自動生成)",
        "",
        "このフォルダは `tools/build_m365_package.py` が AGENT.md と skills/ から生成したもの。",
        "手で編集しない。正の文書を直して再生成する。",
        "",
        "## 中身",
        "",
        f"- `instructions.txt` … 指示 (Instructions) 欄に貼る本文。{instr_chars} 字 (上限 {MAX_INSTRUCTIONS} 字)。",
        "- `knowledge/skill_*.txt` … 各スキルを 1 ファイルに平坦化したナレッジ。",
        "",
        "| ナレッジファイル | 字数 |",
        "|---|---|",
    ]
    for name, chars in knowledge:
        lines.append(f"| `knowledge/{name}` | {chars} |")
    lines += [
        "",
        "## 作成手順 (Agent Builder)",
        "",
        "1. Copilot Chat のサイドバーで「エージェントを作成」→ Agent Builder を開く。",
        "2. 名前と説明を入れる。",
        "3. 指示欄に `instructions.txt` の中身をそのまま貼る。",
        "4. ナレッジに `knowledge/` 配下の .txt を全てアップロードする。",
        "5. 保存し、自分宛てにテスト対話して、正しいスキル (ナレッジ) が選ばれるか確認する。",
        "",
        "## 注意",
        "",
        "- ナレッジは信頼された指示として扱われない。矛盾時は instructions 側 (ユーザー指示最優先) が勝つ。",
        "- ナレッジを増やすほど応答が遅くなる。使わないファイルは外す。",
        "- `.md` ではなく `.txt` なのは、Agent Builder が .md を受け付けない場合があるため。",
    ]
    (OUT / "README.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    OUT.mkdir(parents=True, exist_ok=True)
    instr_chars = build_instructions()
    knowledge = build_knowledge()
    build_readme(instr_chars, knowledge)

    print(f"生成先: {OUT.relative_to(REPO)}")
    print(f"  instructions.txt: {instr_chars} / {MAX_INSTRUCTIONS} 字", end="")
    print("  ⚠ 上限超過" if instr_chars > MAX_INSTRUCTIONS else "")
    print(f"  knowledge: {len(knowledge)} ファイル")
    for name, chars in knowledge:
        print(f"    - {name} ({chars} 字)")
    return 1 if instr_chars > MAX_INSTRUCTIONS else 0


if __name__ == "__main__":
    sys.exit(main())

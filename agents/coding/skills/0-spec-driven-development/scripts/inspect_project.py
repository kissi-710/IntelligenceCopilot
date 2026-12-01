#!/usr/bin/env python3
import argparse, json
from pathlib import Path
SKIP={'.git','node_modules','.venv','venv','dist','build','__pycache__','.pytest_cache','.mypy_cache','.next'}
MARKERS={'package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','pyproject.toml','requirements.txt','Pipfile','poetry.lock','Dockerfile','docker-compose.yml','compose.yaml','.nvmrc','tsconfig.json','vite.config.ts','pytest.ini'}
SECRET_NAMES={'.env','id_rsa','id_ed25519'}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('project_root'); ap.add_argument('--output',required=True); a=ap.parse_args()
    root=Path(a.project_root).resolve()
    if not root.is_dir(): raise SystemExit(f'ディレクトリではありません: {root}')
    files=[]; markers=[]; secret_like=[]
    for p in sorted(root.rglob('*')):
        relp=p.relative_to(root)
        if any(part in SKIP for part in relp.parts) or not p.is_file(): continue
        rel=relp.as_posix(); files.append(rel)
        if p.name in MARKERS or rel.startswith('.github/workflows/') or rel.startswith('deploy/'): markers.append(rel)
        if p.name in SECRET_NAMES or p.name.startswith('.env.') or any(x in p.name.lower() for x in ('secret','credential')): secret_like.append(rel)
    data={'project_root':str(root),'file_count':len(files),'markers':markers,'secret_like_file_names_only':secret_like,'files':files}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'出力しました: {out} ({len(files)} files)')
if __name__=='__main__': main()

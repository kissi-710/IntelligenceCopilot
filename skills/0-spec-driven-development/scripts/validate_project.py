#!/usr/bin/env python3
import argparse, json, shutil, subprocess
from pathlib import Path
def run(cmd,cwd):
    try:
        p=subprocess.run(cmd,cwd=cwd,text=True,capture_output=True,timeout=300)
        return {'command':' '.join(cmd),'status':'passed' if p.returncode==0 else 'failed','exit_code':p.returncode,'stdout':p.stdout[-4000:],'stderr':p.stderr[-4000:]}
    except subprocess.TimeoutExpired: return {'command':' '.join(cmd),'status':'blocked','reason':'300秒でタイムアウト'}
    except OSError as e: return {'command':' '.join(cmd),'status':'blocked','reason':str(e)}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('project_root'); ap.add_argument('--output',required=True); a=ap.parse_args(); root=Path(a.project_root).resolve()
    if not root.is_dir(): raise SystemExit(f'ディレクトリではありません: {root}')
    checks=[]
    if (root/'package.json').exists():
        pm='npm'
        if (root/'pnpm-lock.yaml').exists() and shutil.which('pnpm'): pm='pnpm'
        elif (root/'yarn.lock').exists() and shutil.which('yarn'): pm='yarn'
        if shutil.which(pm):
            try:
                scripts=json.loads((root/'package.json').read_text(encoding='utf-8')).get('scripts',{})
                for name in ('lint','typecheck','type-check','test','build'):
                    if name in scripts: checks.append(run([pm,'run',name],root))
            except (OSError,json.JSONDecodeError) as e: checks.append({'command':'package.json読込','status':'blocked','reason':str(e)})
    py_files=[p for p in root.rglob('*.py') if not any(x in p.parts for x in ('.venv','venv','node_modules'))]
    python=shutil.which('python3') or shutil.which('python')
    if py_files and python:
        checks.append(run([python,'-m','compileall','-q',str(root)],root))
        if any((root/'tests').rglob('test_*.py')) and shutil.which('pytest'): checks.append(run(['pytest','-q'],root))
    if not checks: checks.append({'status':'not run','reason':'対応する検証コマンドを検出できませんでした'})
    summary={s:sum(1 for x in checks if x.get('status')==s) for s in ('passed','failed','blocked','not run')}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps({'project_root':str(root),'checks':checks,'summary':summary},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False)); raise SystemExit(1 if summary['failed'] else 0)
if __name__=='__main__': main()

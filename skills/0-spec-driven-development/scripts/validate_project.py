#!/usr/bin/env python3
import argparse, json, platform, shutil, subprocess
from pathlib import Path
EXCLUDED={'.venv','venv','node_modules'}
def check_syntax(root,py_files):
    errors=[]
    for p in py_files:
        try: compile(p.read_bytes(),str(p),'exec')
        except (SyntaxError,ValueError,OSError) as e: errors.append(f'{p.relative_to(root).as_posix()}: {e}')
    return {'command':f'Python構文確認 ({len(py_files)}ファイル、Python {platform.python_version()})','status':'failed' if errors else 'passed','exit_code':1 if errors else 0,'stdout':'','stderr':'\n'.join(errors)[-4000:]}
def run(cmd,cwd):
    try:
        exe=shutil.which(cmd[0]) or cmd[0]
        p=subprocess.run([exe,*cmd[1:]],cwd=cwd,text=True,errors='replace',capture_output=True,timeout=300)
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
    py_files=[p for p in root.rglob('*.py') if not EXCLUDED.intersection(p.relative_to(root).parts)]
    if py_files:
        checks.append(check_syntax(root,py_files))
        if any((root/'tests').rglob('test_*.py')) and shutil.which('pytest'): checks.append(run(['pytest','-q'],root))
    if not checks: checks.append({'status':'not run','reason':'対応する検証コマンドを検出できませんでした'})
    summary={s:sum(1 for x in checks if x.get('status')==s) for s in ('passed','failed','blocked','not run')}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps({'project_root':str(root),'checks':checks,'summary':summary},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False)); raise SystemExit(1 if summary['failed'] else 0)
if __name__=='__main__': main()

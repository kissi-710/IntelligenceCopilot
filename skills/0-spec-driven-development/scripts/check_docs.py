#!/usr/bin/env python3
import argparse, json, re
from collections import defaultdict
from pathlib import Path
ID_RE=re.compile(r'(?<![A-Za-z0-9_])(?:(?:BR|FR|NFR|REQ|ENV|TEST|DEC|ADR|UC|CON)-?|T-)\d+(?![A-Za-z0-9_])',re.I)
TODO_RE=re.compile(r'\b(?:TODO|TBD|FIXME)\b|未決|要確認',re.I)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('project_root'); ap.add_argument('--output',required=True); a=ap.parse_args(); root=Path(a.project_root).resolve()
    docs=root/'docs'; targets=list(docs.rglob('*.md')) if docs.is_dir() else list(root.rglob('*.md'))
    occurrences=defaultdict(list); unresolved=[]
    for p in targets:
        try: text=p.read_text(encoding='utf-8')
        except UnicodeDecodeError: continue
        rel=p.relative_to(root).as_posix()
        for n,line in enumerate(text.splitlines(),1):
            for ident in ID_RE.findall(line): occurrences[ident.upper()].append({'file':rel,'line':n})
            if TODO_RE.search(line): unresolved.append({'file':rel,'line':n,'text':line.strip()[:240]})
    result={'root':str(root),'markdown_files':len(targets),'ids':dict(sorted(occurrences.items())),'unresolved_markers':unresolved}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'markdown_files':len(targets),'unique_ids':len(occurrences),'unresolved_markers':len(unresolved)},ensure_ascii=False))
if __name__=='__main__': main()

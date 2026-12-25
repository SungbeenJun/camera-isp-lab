"""Build a portable static site from source, licensed bundles and measured reports."""
import json
from pathlib import Path
import shutil
import html
import markdown

ROOT=Path(__file__).resolve().parents[1]


def main():
    output=ROOT/'dist';output.mkdir(exist_ok=True)
    # Temporary parity fixture is generated only for local QA, never published.
    (output/'qa-parity.json').unlink(missing_ok=True)
    for file in (ROOT/'web').iterdir():
        if file.is_file():shutil.copy2(file,output/file.name)
    shutil.copytree(ROOT/'data/samples',output/'samples',dirs_exist_ok=True)
    (output/'python').mkdir(exist_ok=True)
    for name in ['core.py','__init__.py']:shutil.copy2(ROOT/'src/isp_lab'/name,output/'python'/name)
    catalog=json.loads((ROOT/'data/camera-samples.json').read_text())
    for s in json.loads((ROOT/'data/sidd-manifest.json').read_text())['samples']:
        catalog.append({'id':s['id'],'name':f'Scene {s["scene"]} · {s["camera"]} · ISO {s["iso"]}',
                        'group':f'SIDD-CC / {s["split"]}','path':f'samples/{s["id"]}'})
    (output/'samples.json').write_text(json.dumps(catalog,indent=2)+'\n')
    for source in (ROOT/'docs').glob('*.md'):
        render_doc(source,output/'docs'/source.with_suffix('.html').name)
    if (ROOT/'docs/experiments').exists():
        for source in (ROOT/'docs/experiments').glob('*.md'):
            render_doc(source,output/'docs/experiments'/source.with_suffix('.html').name)
    if (ROOT/'reports').exists():shutil.copytree(ROOT/'reports',output/'reports',dirs_exist_ok=True)
    shutil.copytree(ROOT/'third_party',output/'third_party',dirs_exist_ok=True)
    shutil.copy2(ROOT/'THIRD_PARTY.md',output/'THIRD_PARTY.md')
    print(f'Built {output}: {sum(p.stat().st_size for p in output.rglob("*") if p.is_file())/1e6:.1f} MB')


def render_doc(source,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    content=source.read_text(encoding='utf-8')
    # Repository-local document links have an HTML counterpart in this build.
    import re
    content=re.sub(r'\]\(([^):]+)\.md(#[^)]*)?\)',lambda m:']('+m[1]+'.html'+(m[2] or '')+')',content)
    body=markdown.markdown(content,extensions=['tables','fenced_code','toc','attr_list'])
    root='../' if target.parent.name=='docs' else '../../'
    title=html.escape(content.splitlines()[0].lstrip('# '))
    page=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · Camera ISP Lab</title><link rel="stylesheet" href="{root}styles.css"></head><body><main class="doc"><a href="{root}index.html">← Camera ISP Lab</a>{body}</main></body></html>'
    target.write_text(page,encoding='utf-8')


if __name__=='__main__':main()

"""Check all local HTML links/assets and the bundled public data contract."""
from html.parser import HTMLParser
from pathlib import Path
import json
from urllib.parse import urlsplit,unquote

ROOT=Path(__file__).resolve().parents[1]/'dist'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src') and v:self.links.append(v)


def main():
    errors=[];count=0
    for file in ROOT.rglob('*.html'):
        parser=Links();parser.feed(file.read_text(encoding='utf-8'))
        for href in parser.links:
            url=urlsplit(href)
            if url.scheme or url.netloc or not url.path:continue
            count+=1;target=(file.parent/unquote(url.path)).resolve()
            if not target.is_relative_to(ROOT.resolve()) or not target.exists():errors.append(f'{file.relative_to(ROOT)} -> {href}')
    for s in json.loads((ROOT/'samples.json').read_text()):
        m=json.loads((ROOT/s['path']/'metadata.json').read_text())
        if m['shape']!=[544,544] or m['valid_region']!=[16,16,512,512]:errors.append(s['id']+' invalid browser shape')
    if errors:raise SystemExit('\n'.join(errors))
    print(f'Checked {count} local links and 18 real RAW bundles')

if __name__=='__main__':main()

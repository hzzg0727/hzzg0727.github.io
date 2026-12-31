"""Validate the publishable tree, including offline and directory-style URLs."""
import json
import re
from datetime import datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://hzzg0727.github.io'
papers = json.loads((ROOT/'site_src/papers.json').read_text(encoding='utf8'))

def verify_file(target):
    resolved = target.resolve()
    name = resolved.relative_to(ROOT)
    assert name.parts[0] not in ('site_src', 'maintenance', '.git'), name
    assert resolved.is_file(), name
    assert resolved.name in {p.name for p in resolved.parent.iterdir()}, name

class Links(HTMLParser):
    refs = 0
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        url = values.get('href') or values.get('src')
        if not url or url.startswith('#'):
            return
        if url.startswith(HOST+'/'):
            url = url[len(HOST):]
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            assert parsed.scheme in ['mailto','https'], url
            return
        rel = unquote(parsed.path)
        if rel.endswith('/'):
            rel += 'index.html'
        verify_file(ROOT/rel[1:] if rel.startswith('/') else self.page.parent/rel)
        self.refs += 1

parser = Links()
files = [p for p in ROOT.rglob('*.html')
         if p.relative_to(ROOT).parts[0] not in ('maintenance','site_src','.git')]
for page in files:
    parser.page = page
    text = page.read_text(encoding='utf8')
    assert '<html lang="en">' in text and '{{' not in text and '{%' not in text, page
    assert 'maintenance/' not in text and 'file:///' not in text and 'OneDrive' not in text, page
    parser.feed(text)
parser.close()
for svg in (*ROOT.glob('images/*.svg'), *ROOT.glob('assets/*.svg')):
    ET.parse(svg)
urls = [el.text for el in ET.parse(ROOT/'sitemap.xml').findall('.//{*}loc')]
assert len(set(urls)) == len(urls)
for url in urls:
    assert url.startswith(HOST+'/')
    verify_file(ROOT / (url[len(HOST)+1:] + ('index.html' if url.endswith('/') else '')))
entries = ET.parse(ROOT/'feed.xml').findall('{*}entry')
assert len(entries)==len(papers)
assert {e.findtext('{*}id') for e in entries} == {'https://doi.org/'+p['doi'] for p in papers}
for e in entries:
    datetime.fromisoformat(e.findtext('{*}updated').replace('Z','+00:00'))
assert len(files) == len(urls) + 7, 'Unexpected page count. Check aliases or stale outputs.'
assert len({p['doi'].casefold() for p in papers})==len(papers)
assert {p.stem for p in (ROOT/'bib').glob('*.bib')}=={p['id'] for p in papers}
assert not any('arxiv' in p['doi'].lower() for p in papers)
who = json.loads((ROOT/'site_src/profile.json').read_text(encoding='utf8'))['name']
first_count = sum(p['authors'][0]==who for p in papers)
expected = f'{len(papers)} journal articles · {first_count} as first author'
listing = (ROOT/'publications/index.html').read_text(encoding='utf8')
cv = (ROOT/'cv/index.html').read_text(encoding='utf8')
assert expected in listing and expected in cv
assert listing.count('data-doi=') == cv.count('<li>') == len(papers)
bib_keys = set()
for paper in papers:
    key = paper['id']
    assert f'{HOST}/publication/{key}.html' in urls
    assert listing.count(f'data-doi="{paper["doi"]}"')==1
    assert cv.count(f'href="../publication/{key}.html"')==1
    bib = (ROOT / 'bib' / (key+'.bib')).read_text(encoding='utf8')
    bib_key = re.match(r'@article\{([^,]+),',bib)[1]
    assert bib_key not in bib_keys, bib_key
    bib_keys.add(bib_key)
    decoded = bib.replace(r'{\"u}', 'ü').replace('$_2$', '₂')
    assert paper['doi'] in bib and paper['title'] in decoded
    assert ' and '.join(paper['authors']) in decoded
    assert 'pages = {'+paper['pages'].replace('–','--')+'}' in bib
    assert 'volume = {'+paper['volume']+'}' in bib
    assert 'year = {'+paper.get('issued',key)[:4]+'}' in bib
    assert re.fullmatch(r'10\.\d{4,9}/\S+',paper['doi'])
    detail=(ROOT/'publication'/(key+'.html')).read_text(encoding='utf8')
    assert f'href="../publication/{key}.html">Abstract<' in listing, key
    abstract = re.search(r'<section class="block abstract">\s*<h2>Abstract</h2>(.*?)</section>',detail,re.S)
    assert abstract and paper.get('abstract','').strip(), key
    content = re.findall(r'<(?:h3|p)>(.*?)</(?:h3|p)>',abstract[1],re.S)
    expected_parts = [line for line in paper['abstract'].splitlines() if line]
    assert [unescape(part) for part in content]==expected_parts, key
    names=re.findall(r'<meta name="citation_author" content="([^"]+)">',detail)
    assert [unescape(name) for name in names] == paper['authors']
    assert paper['title'] in unescape(detail)
    if 'issue' in paper:
        assert 'number = {'+paper['issue']+'}' in bib
        assert f'name="citation_issue" content="{paper["issue"]}"' in detail
assert (ROOT/'.nojekyll').is_file()
assert (ROOT/'files/Yubin-Gao-CV.pdf').read_bytes().startswith(b'%PDF-')
print(f'OK: {len(files)} HTML files, {parser.refs} local references, {len(papers)} citations and feed entries, {first_count} first-author articles.')

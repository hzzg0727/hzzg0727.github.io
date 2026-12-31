"""Render public HTML in place. Run from anywhere with Python 3.10+."""
import posixpath
from datetime import date, datetime
from pathlib import Path
from xml.sax.saxutils import escape

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from catalog import load_catalog

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
HOST = 'https://hzzg0727.github.io'
person, papers = load_catalog()
by_id = {paper['id']: paper for paper in papers}
for p in papers:
    if not p.get('abstract', '').strip():
        raise ValueError(f"Missing published abstract for {p['id']}")
    p['month_label'] = datetime.strptime(p['month'], '%Y-%m').strftime('%b %Y')
    p['path'] = f"publication/{p['id']}.html"
    p['url'] = 'https://doi.org/' + p['doi']
    p['bib'] = 'bib/' + p['id'] + '.bib'

nav = {'': 'Home', 'research/': 'Research', 'publications/': 'Publications'}
sections = {}
for key, label in [('projects','Projects'), ('blog','Blog'), ('life','Life')]:
    if person[key]:
        nav[key+'/'] = label
        sections[key] = person[key]
nav['cv/'] = 'CV'
env = Environment(loader=FileSystemLoader(SRC / 'templates'),
                  autoescape=select_autoescape(['html']), undefined=StrictUndefined,
                  trim_blocks=True, lstrip_blocks=True)
env.globals.update(me=person, papers=papers, by_id=by_id, nav=nav, host=HOST,
                   year=date.today().year,
                   first_count=sum(p['first_author'] for p in papers),
                   last_updated=max(p['updated'] for p in papers))
pages = {}

def write(path, content):
    out = ROOT / path
    assert out.resolve().is_relative_to(ROOT)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content.rstrip()+'\n', encoding='utf-8', newline='\n')

def page(path, template, title, section='', summary=None, listed=True, **context):
    filename = path + 'index.html' if not path or path.endswith('/') else path
    def link(target):
        if path == '404.html':
            return HOST + '/' + target
        dest = target + 'index.html' if not target or target.endswith('/') else target
        return posixpath.relpath(dest, posixpath.dirname(filename) or '.')
    canonical = HOST + '/' + path
    if listed:
        pages[path] = title
    html = env.get_template(template+'.html').render(
        path=path, link=link, section=section, canonical=canonical,
        title=title, summary=summary or person['bio'], **context)
    write(filename, html)

def bibtex(p):
    key = p['authors'][0].split()[-1] + str(p['year']) + p['month'][5:7]
    title = p['title'].replace('₂', '$_2$')
    authors = ' and '.join(p['authors']).replace('ü', r'{\"u}')
    fields = dict(title='{'+title+'}', author=authors, journal=p['journal'], volume=p['volume'])
    if 'issue' in p:
        fields['number'] = p['issue']
    fields.update(pages=p['pages'].replace('–','--'), year=str(p['year']), doi=p['doi'])
    if 'language' in p:
        fields['language'] = p['language']
    lines = [f'  {k} = {{{v}}}' for k,v in fields.items()]
    return '@article{'+key+',\n'+',\n'.join(lines)+'\n}'

page('', 'home', 'Home')
page('research/', 'research', 'Research', 'research/')
page('publications/', 'publications', 'Publications', 'publications/',
     'Research articles, reviews and tutorials by Yubin Gao and collaborators.')
page('cv/', 'cv', 'Curriculum vitae', 'cv/')
for p in papers:
    write(p['bib'], bibtex(p))
    page(p['path'], 'paper', p['title'], 'publications/', p['summary'], paper=p)

# Content appears only after a section has at least one curated entry.
for key, entries in sections.items():
    from markdown_it import MarkdownIt
    folder = key+'/'
    page(folder, 'entries', nav[folder], folder, entries=entries)
    for entry in entries:
        source = (SRC / key / (entry['slug']+'.md')).read_text(encoding='utf8')
        body = MarkdownIt('commonmark', {'html':False}).enable('table').render(source)
        page(folder+entry['slug']+'/', 'entry', entry['title'], folder,
             entry['summary'], body=body)
page('sitemap/', 'sitemap', 'Sitemap', pages=pages.copy())
page('404.html', 'missing', 'Page not found', listed=False)
for alias, destination in {
    'about.html':'', 'about/':'', 'resume.html':'cv/',
    'publication/2024-11-06.html':'publication/2024-12-01.html',
    'year-archive/':'blog/' if 'blog' in sections else '',
    'wordpress/blog-posts/':'blog/' if 'blog' in sections else '',
}.items():
    page(alias, 'redirect', 'Redirect', listed=False, destination=destination)
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      ''.join(f'  <url><loc>{HOST}/{escape(path)}</loc></url>\n' for path in pages) + '</urlset>')
write('robots.txt', f'User-agent: *\nDisallow: /site_src/\nSitemap: {HOST}/sitemap.xml')
write('feed.xml',env.get_template('feed.xml').render())
(ROOT / '.nojekyll').touch()
print(f'Built {len(pages)} public pages, {len(papers)} publications and citations.')

"""Generate the downloadable English CV from the same records as the website."""
from itertools import groupby
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from catalog import SRC, load_catalog

profile, papers = load_catalog()
output = SRC.parent/'files/Yubin-Gao-CV.pdf'
output.parent.mkdir(exist_ok=True)
pdf = Canvas(str(output), pagesize=A4, invariant=1)
pdf.setTitle(profile['name']+' | Curriculum vitae')
pdf.setAuthor(profile['name'])
pdf.setSubject('Optical Engineering, Zhejiang University')
w, h = A4
left, right = 40, w-40
ink, teal, muted = '#172E42', '#006F71', '#435768'
sans, bold, serif = 'Helvetica', 'Helvetica-Bold', 'Times-Roman'

def line(y, color='#D4E0E4'):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(0.65)
    pdf.line(left,y,right,y)

def label(x,y,text,font=sans,size=10,color=ink,end=False,url=None):
    pdf.setFont(font,size)
    pdf.setFillColor(HexColor(color))
    width = pdf.stringWidth(text,font,size)
    if end:
        x -= width
    assert x+width < right+1 and x >= left-1, text
    pdf.drawString(x,y,text)
    if url:
        pdf.linkURL(url,(x,y-2,x+width,y+size),relative=0,thickness=0)

def heading(y,text):
    label(left,y,text,serif,17,teal)
    line(y-6)
    return y-23

def initials(name):
    *given, last = name.split()
    return ' '.join([*(part[0]+'.' for part in given), last])

def para(text,font,size,leading,color=ink,*,width=None):
    p=Paragraph(text,ParagraphStyle('plain',fontName=font,fontSize=size,
                  leading=leading,textColor=HexColor(color),spaceAfter=0))
    p.wrap(width if width is not None else right-left-42, h)
    return p

label(left,h-62,profile['name'],serif,33)
label(left,h-81,profile['role'],bold,11)
label(left,h-96,profile['university']+', '+profile['location'],sans,10,muted)
web='hzzg0727.github.io'
label(right,h-53,profile['email'],sans,10,teal,True,'mailto:'+profile['email'])
label(right,h-69,web,sans,10,teal,True,'https://'+web+'/')
orcid=profile['links']['ORCID']
label(right,h-85,'ORCID  '+orcid.rsplit('/',1)[1],sans,9.6,teal,True,orcid)
line(h-109,teal)
label(left,h-127,'Research',bold)
label(left+65,h-127,'Geometric phase, metasurface design and broadband imaging with metalenses.')
y=heading(h-156,'Education')
for dates,degree,note in profile['education']:
    label(left,y,dates.replace('–','-'),bold,9.8,muted)
    label(left+94,y,degree,bold,10.3)
    label(left+94,y-13,profile['university']+('   /   '+note if note else ''),sans,9.8,muted)
    y-=32

y=heading(y-6,'Technical skills')+9
skill_width=155
for skill,items in profile['skills'].items():
    name=para(escape(skill),bold,9.6,12,width=skill_width-9)
    name.drawOn(pdf,left,y-name.height)
    cursor=y
    for i,item in enumerate(items.splitlines()):
        value=para(escape(item),sans,10,12.5,width=right-left-skill_width)
        cursor-=value.height + (4 if i else 0)
        value.drawOn(pdf,left+skill_width,cursor)
    y=min(y-name.height,cursor)-10

y-=5

def format_title(title):
    # Keep short trailing phrases with their nouns on wrapped titles.
    text = title.replace('–', '-')
    width = right-left-42
    def measure(s):
        return pdf.stringWidth(s.replace('₂','2'), bold, 10.8)
    lines = [text]
    if measure(text)>width:
        splits = [(text[:i],text[i+1:]) for i,c in enumerate(text) if c==' ']
        pairs = [(a,b) for a,b in splits if max(measure(a),measure(b))<=width]
        if pairs:
            lines = min(pairs,key=lambda pair:abs(measure(pair[0])-measure(pair[1])))
    return '<br/>'.join(escape(s) for s in lines).replace('₂','<sub rise="2.3">2</sub>')


def entry(p):
    authors=', '.join(('<b>'+initials(a)+'</b>') if a==profile['name'] else initials(a)
                      for a in p['authors'])
    journal=escape(p['journal'].replace('–','-'))
    issue=f'({p["issue"]})' if 'issue' in p else ''
    details=f'<i>{journal}</i> <b>{p["volume"]}</b>{issue}, {p["pages"].replace("–","-")}'
    if 'language' in p:
        details+=f' (in {p["language"]})'
    title=format_title(p['title'])
    rows=[para(title,bold,10.8,13.6),
          para(authors,sans,10,13),
          para(details,sans,10,13,muted),
          para('doi.org/'+p['doi'],sans,9.2,12,teal)]
    return p, rows, sum(r.height for r in rows)


# Measure whole entries before drawing. Prefer a year boundary at the page break.
first_top=y-31
next_top=h-99
bottom=57
min_gap=12
pages=[[]]
remaining=first_top-bottom
for year, group in groupby(papers,key=lambda p:p['year']):
    batch=[entry(p) for p in group]
    height=sum(e[2] for e in batch)+min_gap*(len(batch)-1)
    if pages[-1] and remaining<height<=next_top-bottom:
        pages.append([])
        remaining=next_top-bottom
    for item in batch:
        if remaining<item[2]:
            pages.append([])
            remaining=next_top-bottom
        if item[2]>remaining:
            raise ValueError(f'Publication too long for one page: {item[0]["id"]}')
        pages[-1].append(item)
        remaining-=item[2]+min_gap

for num, entries in enumerate(pages,1):
    if num==1:
        heading(y-14,'Publications')
        first_count=sum(p['first_author'] for p in papers)
        label(right,y-13,f'{len(papers)} journal articles  /  {first_count} as first author',
              sans,10,muted,True)
        y=first_top
    else:
        label(left,h-58,'Publications',serif,27)
        label(right,h-56,profile['name'],bold,12,teal,True)
        line(h-76,teal)
        y=next_top
    gap=min(31,(y-bottom-sum(e[2] for e in entries))/max(1,len(entries)-1))
    for index,(paper,rows,height) in enumerate(entries):
        top=y
        if index:
            line(y+gap/2,'#E3EBEF')
        label(left,y-10,str(paper['year']),bold,10,teal)
        for row in rows:
            y-=row.height
            row.drawOn(pdf,left+42,y)
        assert y>=bottom-0.1
        pdf.linkURL('https://doi.org/'+paper['doi'],(left+42,y,right,top),relative=0,thickness=0)
        y-=gap
    line(39)
    label(left,24,profile['name']+'    /    Curriculum vitae',sans,8.8,muted)
    label(right,24,f'{num}  /  {len(pages)}',sans,9,muted,True)
    pdf.showPage()
pdf.save()
print('Wrote',output,'Articles per page:',[len(page) for page in pages])

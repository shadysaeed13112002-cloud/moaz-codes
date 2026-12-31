"""Builds index.html (the student's copy page) from src/<page>/*.  Run after every edit: python3 build.py"""
import hashlib, html, json, os, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://shadysaeed13112002-cloud.github.io/moaz-codes/'
PAGES = [('index','Home · الرئيسية')]
F = [('Page Title','title.txt',1),('Page Slug','slug.txt',1),('Meta Description','description.txt',3),
     ('OG Image','assets/og-image.jpg',1),('Favicon','assets/favicon.png',1),
     ('Header code','header.html',10),('Body code','body.html',10),('Footer code','footer.html',10)]
old = json.load(open('version.json')) if os.path.exists('version.json') else {'fields': {}}
new, out, nav = {}, '', ''
for pid, pname in PAGES:
    nav += f'<a href="#p-{pid}">{pname}<i></i></a>'
    out += f'<section id="p-{pid}"><h2>{pname}</h2>'
    for title, fn, rows in F:
        key = f'{pid}/{fn}'
        img = fn.startswith('assets/')
        v = SITE+fn if img else open('src/'+key, newline='', encoding='utf-8').read()
        h = hashlib.sha256(open(fn,'rb').read() if img else v.encode()).hexdigest()[:12]
        p = old['fields'].get(key)
        at = 0 if p is None else p['at'] if p['h'] == h else int(time.time())   # 0 = never edited
        new[key] = {'h': h, 'at': at}
        size = 'link' if img else f'{round(len(v.encode())/1024)} KB' if fn.endswith('.html') else f'{len(v)} chars'
        out += (f'<div class="f" data-k="{key}" data-h="{h}" data-at="{at}"><div class="h"><b>{title}</b><span>{size}</span><em></em>'
                f'<button type="button">Copy</button></div><textarea readonly rows="{rows}" dir="auto">{html.escape(v)}</textarea>'
                + (f'<div class="im"><img src="{fn}?h={h}" alt=""><a href="{fn}?h={h}" download>Download the image · نزّل الصورة</a></div>' if img else '') + '</div>')
    out += '</section>'
page = open('template.html', encoding='utf-8').read().replace('{{NAV}}', nav).replace('{{FIELDS}}', out)
ver = hashlib.sha256(page.encode()).hexdigest()[:12]
open('index.html', 'w', encoding='utf-8').write(page.replace('{{VERSION}}', ver))
json.dump({'version': ver, 'fields': new}, open('version.json', 'w'), indent=1)
print(ver, [k for k in new if new[k] != old['fields'].get(k)])

# preview.html: the page as MeNooN shows it, to look at the design.  The platform SDK is left out, so nothing is sent from here.
WRAP = open('preview-wrap.html', encoding='utf-8').read()
NAME = {'index': 'preview.html'}
for pid, _ in PAGES:
    r = lambda n: open(f'src/{pid}/{n}', newline='', encoding='utf-8').read()
    doc = WRAP.replace('{{T}}', html.escape(r('title.txt'))).replace('{{H}}', r('header.html')).replace('{{B}}', r('body.html')).replace('{{F}}', r('footer.html'))
    doc = doc.replace('<script src="https://api.gammal.tech/sdk-web.js"></script>', '')
    for a, z in (('href="/#', 'href="preview.html#'), ('href="/"', 'href="preview.html"')): doc = doc.replace(a, z)
    open(NAME[pid], 'w', encoding='utf-8', newline='').write(doc)

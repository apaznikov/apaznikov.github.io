"""theme_field.py: "Field", a CV set in one typeface between two covers of one colour.

The page opens on a field of deep viridian holding the name, the role, the one-sentence research statement and the
links, and it closes on the same field holding the contact. Between the two covers is plain paper: one dark ink, the
same viridian as the second ink (section names, dates, links), and nothing else. One family, Piazzolla, in three
static instances (text, semibold, display), autohinted; a strict scale of five sizes; real small caps for the quiet level.
No pictures but the portrait, no rules but hairlines, no devices. render(C, out, ctx) writes the variant."""
import hashlib
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'field'

NE = '<span class="ar" aria-hidden="true">↗</span>'
RT = '<span class="ar" aria-hidden="true">→</span>'
KIND = {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'}


def ver(out, name):
    return f'{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def by_year(C):
    """Publications newest first (a stable sort, so the order within a year is the list's own)."""
    return sorted(C.PUBS, key=lambda p: -p['year'])


def back(C, current):
    """The closing cover, the page's footer: the address, the profiles, the CV."""
    home = '' if current == 'index.html' else '<li><a href="index.html">Home</a></li>'
    return f'''<footer class="back" id="contact" aria-labelledby="ct-h">
<div class="wrap sec">
<h2 id="ct-h">Contact</h2>
<div class="main">
<p class="mail"><a href="index.html#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<ul class="links">{home}{''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in K.CONTACT)}<li><a href="{K.CV}">CV (PDF)</a></li></ul>
<p class="colophon">Set in Piazzolla. Last updated December 2026.</p>
</div>
</div>
</footer>'''


def shell(C, ctx, out, title, desc, current, cover, body, extra_js=''):
    nav = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    mode = ''.join(f'<button type="button" data-mode="{m}" aria-pressed="{"true" if m == "auto" else "false"}">{t}</button>'
                   for m, t in (('auto', 'Auto'), ('light', 'Light'), ('dark', 'Dark')))
    brand = ('<a class="brand" href="index.html">Alexey Paznikov</a>' if current != 'index.html'
             else '<span class="brand" aria-hidden="true"></span>')
    return f'''<!doctype html>
<html lang="en" data-v="{ctx.key}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<meta name="color-scheme" content="light dark">
{K.HEAD_JS}
<link rel="preload" href="fonts/field-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/field-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(out, 'home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="topbar">
<div class="wrap bar">
{brand}
<nav aria-label="Site"><ul>{nav}</ul></nav>
<div class="mode" role="group" aria-label="Colour theme">{mode}</div>
</div>
</header>
<main id="main">
<div class="cover">
{cover}
</div>
{body}
</main>
{back(C, current)}
<script>
(function(){{var r=document.documentElement,bs=[].slice.call(document.querySelectorAll('.mode button'));
function cur(){{var a=r.getAttribute('data-theme');return a==='light'||a==='dark'?a:'auto'}}
function show(){{var c=cur();bs.forEach(function(b){{b.setAttribute('aria-pressed',b.getAttribute('data-mode')===c?'true':'false')}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{var m=b.getAttribute('data-mode');
if(m==='auto'){{r.removeAttribute('data-theme');try{{localStorage.removeItem('home-theme')}}catch(e){{}}}}
else{{r.setAttribute('data-theme',m);try{{localStorage.setItem('home-theme',m)}}catch(e){{}}}}show()}})}});show();
/* on a narrow screen the bar has two rows: only the navigation row stays at the top */
var tb=document.querySelector('.topbar'),nv=tb&&tb.querySelector('nav'),md=tb&&tb.querySelector('.mode');
function stick(){{if(!nv)return;var two=nv.offsetTop>md.offsetTop+md.offsetHeight/2;tb.style.top=two?(-nv.offsetTop)+'px':'';
r.style.scrollPaddingTop=(tb.offsetHeight-(two?nv.offsetTop:0)+16)+'px'}}
addEventListener('resize',stick);stick();
addEventListener('beforeprint',function(){{document.querySelectorAll('details').forEach(function(d){{d.setAttribute('data-was',d.open?'1':'0');d.open=true}})}});
addEventListener('afterprint',function(){{document.querySelectorAll('details[data-was]').forEach(function(d){{d.open=d.getAttribute('data-was')==='1'}})}});
}})();
</script>
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def sec(hid, title, inner, anchor=''):
    a = f' id="{anchor}"' if anchor else ''
    return (f'<section class="wrap sec"{a} aria-labelledby="{hid}">\n<h2 id="{hid}">{title}</h2>\n'
            f'<div class="main">\n{inner}\n</div>\n</section>')


def parts(C, p):
    """(title html, authors html, venue text): the title as the citation words it, linked when the paper has a link."""
    a, t, v = K.split(p['text'])
    return C.title_html(p, t.strip()), C.mark_self(a.strip().rstrip(',')), K.venue_clean(v)[1].strip()


def get(C, p):
    u = p.get('url')
    if not u:
        return ''
    lab = 'PDF' if u.endswith('.pdf') else 'DOI'
    return f' <a class="get" href="{C.esc(u)}" tabindex="-1" aria-hidden="true">{lab}{NE}</a>'


def paper(C, p, tags=True):
    ti, au, ve = parts(C, p)
    t = ''
    if tags:
        t = f' <span class="kind">{KIND[p["kind"]]}</span>' + (' <span class="kind">in Russian</span>' if p['ru'] else '')
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}" data-year="{p["year"]}">'
            f'<p class="ti">{ti}</p><p class="au">{au}</p><p class="ve">{C.esc(ve)}{get(C, p)}{t}</p></li>')


def home(C, ctx, out):
    esc = C.esc
    # the profile links; Publications is left to the site navigation and the Publications section
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS if h != 'publications.html')
    cover = f'''<div class="wrap mast">
<div class="who">
<h1 id="name">Alexey Paznikov</h1>
<p class="role"><span>Senior Research Fellow</span> <span>National University of Singapore</span></p>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<nav aria-label="Profiles"><ul class="links">{links}</ul></nav>
</div>
<img class="portrait" src="photo-480.webp" width="480" height="640" alt="Alexey Paznikov">
</div>'''
    now = ''.join(f'<li><span class="d">{d}</span><p>{h}</p></li>' for d, h in K.now_items(C))
    work = ''.join(
        f'<li><span class="d">{esc(y)}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p>'
        + (f'<p class="go"><a href="{u}">{esc(lab)}{NE}</a></p>' if u else '') + '</div></li>'
        for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    courses = ''.join(
        f'<li><span class="d">{esc(kick.split(" · ")[1])}</span><div><h3><a href="{u}">{esc(t)}</a></h3>'
        f'<p class="kick">{esc(kick.split(" · ")[0])}</p><p>{esc(b)}</p>'
        f'<p class="go"><a href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}{RT}</a></p></div></li>'
        for kick, t, b, u, go, key in K.courses(C))
    pos = ''.join(f'<li><span class="d">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    recent = ''.join(paper(C, p, tags=False) for p in by_year(C)[:5])

    def det(title, items, open_=False):
        lis = ''.join(f'<li>{esc(i)}</li>' for i in items)
        return (f'<details{" open" if open_ else ""}><summary><span class="st">{title}</span> <span class="ct">{len(items)}</span></summary>'
                f'<ul class="plain">{lis}</ul></details>')

    body = '\n'.join([
        sec('now-h', 'Now', f'<ul class="dated now">{now}</ul>'),
        sec('research-h', 'Research', f'''<div class="areas">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
<h3 class="sub">Selected work</h3>
<ul class="dated">{work}</ul>''', 'research'),
        sec('teaching-h', 'Teaching', f'''<ul class="dated">{courses}</ul>
<p class="note"><b>Courses taught.</b> Parallel Programming, Computer Systems, Performance Engineering (Compiler
Optimisation), Parallel Computing Technologies, Object-oriented Programming (C++).</p>
<p class="note"><b>Supervision.</b> {K.SUPERVISION}</p>''', 'teaching'),
        sec('pubs-h', 'Publications', f'''<h3 class="sub">Most recent</h3>
<ol class="papers">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{RT}</a></p>'''),
        sec('exp-h', 'Experience', f'''<ul class="dated">{pos}</ul>
<p class="note"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>'''),
        sec('svc-h', 'Funding and service', det('Research grants, as principal investigator', C.GRANTS, True)
            + det('Program committees and editorial boards', C.COMMITTEES) + det('Honours and awards', C.HONORS)),
    ])
    return shell(C, ctx, out, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and '
                 'parallel systems; data-race detection.', 'index.html', cover, body)


def publications(C, ctx, out):
    c = K.counts(C)
    years = []
    for p in by_year(C):
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    groups = ''.join(
        f'<section class="sec year" id="y{y}" aria-labelledby="yh{y}"><h2 id="yh{y}">{y if y else "Undated"}</h2>'
        f'<ol class="papers main">{"".join(paper(C, p) for p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    kinds = ''.join(f'<button type="button" aria-pressed="{"true" if k == "all" else "false"}" data-v="{k}">{t} <span class="n">{c[k]}</span></button>'
                    for k, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    cover = f'''<div class="wrap mast slim">
<div class="who">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first.
A title links to the paper where a DOI or a PDF exists.</p>
</div>
</div>'''
    body = f'''
<div class="wrap sec filters-row">
<h2 class="sr-only" id="flt-h">Filter</h2>
<div class="main filters" role="search" aria-labelledby="flt-h">
<label for="q">Search titles, co-authors, venues and years</label>
<input id="q" type="search" autocomplete="off" placeholder="e.g. race detection, MPI, 2019">
<div class="seg" id="kind" role="group" aria-label="Kind">{kinds}</div>
<label class="ck"><input type="checkbox" id="en"> English only <span class="n">{c['en']}</span></label>
<p id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</p>
</div>
</div>
<div class="wrap list">
{groups}
<div class="sec" id="empty" hidden><span></span><div class="main"><p>No publication matches these filters.</p>
<button type="button" id="clear">Show all {len(C.PUBS)}</button></div></div>
<div class="sec"><span></span><p class="main note">The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p></div>
</div>
'''
    return shell(C, ctx, out, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with search and filters.',
                 'publications.html', cover, body, f'<script src="{ver(out, "pubs.js")}"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    if out.resolve() != HERE.parent.resolve():
        shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx, out), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx, out), encoding='utf-8')

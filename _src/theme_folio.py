"""theme_folio.py: "Folio", the homepage set as a page of a well-made book. One text face (Alegreya) with real small
caps and old-style figures; a measured text block with the section names standing in the margin beside it; two inks,
black and a deep red for the name, the marginal heads and the links. The publication list is set as a bibliography:
hanging numbers, title first, authors in small caps, italic only for the name of the journal or conference.
No ornaments, no rules for decoration, no pictures except the portrait.

Text comes from content.py (C) and homekit.py (K); the research areas, courses taught and education are the live
page's own sentences (theme_monograph.py); the short labels of this design are in LABELS below."""
import hashlib
import re
import shutil
from pathlib import Path

import homekit as K
from theme_monograph import numbered

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'folio'

LABELS = {
    'kinds': {'journal': 'journal', 'conference': 'conference', 'preprint': 'preprint'},
    'ru': 'in Russian',
    'empty': 'No paper matches the search and filters.', 'clear': 'Clear the search and filters',
    'search': 'Search titles, co-authors, venues and years', 'placeholder': 'Title, co-author, venue or year',
    'theme': 'Colour theme',
}

AREAS = [
    ('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang '
     'transformations, profiling and instrumentation.'),
    ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed '
     'data structures.'),
    ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and '
     'non-volatile memory, OpenMP.'),
]
COURSES_TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel '
                  'Computing Technologies · Object-oriented Programming (C++).')

# dark-scheme tokens, emitted under both the system-dark and the forced-dark selector
DARK = ('color-scheme: dark; --paper: #161411; --ink: #ede8de; --ink-2: #d3ccbf; --muted: #a8a093; --red: #ec8670; '
        '--red-2: #f4ab9a; --hair: #3a352e; --field: #8f877a; --sel: #5a2a24; --focus: #f4ab9a;')


def ver(out, name):
    return f'{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def shell(C, ctx, out, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}{" class=\"cv\"" if h == K.CV else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    mode = ''.join(f'<button type="button" data-mode="{m}" aria-pressed="{"true" if m == "auto" else "false"}">{t}</button>'
                   for m, t in (('auto', 'Auto'), ('light', 'Light'), ('dark', 'Dark')))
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
<link rel="preload" href="fonts/folio-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(out, 'home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top" id="top"><div class="bar">
<a class="brand" href="index.html"><span class="fn">Alexey </span>Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<div class="mode" role="group" aria-label="{LABELS['theme']}">{mode}</div>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="page"><div class="text">
<p>Set in Alegreya. Last updated December 2026. <a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></div></footer>
<script>
(function(){{var r=document.documentElement,bs=[].slice.call(document.querySelectorAll('.mode button'));
function cur(){{var a=r.getAttribute('data-theme');return a==='light'||a==='dark'?a:'auto'}}
function show(){{var c=cur();bs.forEach(function(b){{b.setAttribute('aria-pressed',b.getAttribute('data-mode')===c?'true':'false')}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{var m=b.getAttribute('data-mode');
if(m==='auto'){{r.removeAttribute('data-theme');try{{localStorage.removeItem('home-theme')}}catch(e){{}}}}
else{{r.setAttribute('data-theme',m);try{{localStorage.setItem('home-theme',m)}}catch(e){{}}}}show()}})}});show();
var top=document.getElementById('top');addEventListener('scroll',function(){{top.classList.toggle('stuck',scrollY>8)}},{{passive:true}});
addEventListener('beforeprint',function(){{document.querySelectorAll('details').forEach(function(d){{d.setAttribute('data-was',d.open?'1':'0');d.open=true}})}});
addEventListener('afterprint',function(){{document.querySelectorAll('details[data-was]').forEach(function(d){{d.open=d.getAttribute('data-was')==='1'}})}});
}})();
</script>
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def nobr(h):
    """Keep a hyphenated name on one line (an HTML fragment in, the same fragment out)."""
    return h.replace('RISC-V', '<span class="nw">RISC-V</span>')


def sect(name, hid, inner, sid=None, cls=''):
    """A section of the page: its name in the margin, its text in the measure."""
    i = f' id="{sid}"' if sid else ''
    return (f'<section class="page sec{" " + cls if cls else ""}"{i} aria-labelledby="{hid}">\n'
            f'<h2 class="mh" id="{hid}">{name}</h2>\n<div class="text">\n{inner}\n</div>\n</section>')


# ---- the bibliography

_SEP = re.compile(r'\s[–-]\s|,\s(?=(?:19|20)\d\d)|\.\s(?=(?:19|20)\d\d)|\s\((?=Vol\.)')


def venue_html(C, v):
    """The venue with only the journal or conference name in italic; the rest (year, volume, pages) stays roman.
    A separator inside a quoted conference name does not end the name."""
    esc = C.esc
    lead = ''
    m = re.match(r'In\s', v)
    if m:
        lead, v = v[:m.end()], v[m.end():]
    if v.startswith('('):
        return esc(lead + v)
    cut = None
    for s in _SEP.finditer(v):
        pre = v[:s.start()]
        if (pre.count('“') + pre.count('”')) % 2 == 0 and pre.count('(') == pre.count(')'):
            cut = s.start()
            break
    if cut is None:
        cut = len(v)
    name, rest = v[:cut], v[cut:]
    if name.endswith('.'):
        name, rest = name[:-1], '.' + rest
    if not name.strip():
        return esc(lead + v)
    return f'{esc(lead)}<i>{esc(name)}</i>{esc(rest)}'


def entry(C, n, p, tag='li'):
    """One paper, title first: hanging number, title (linked), authors in small caps, venue, kind, DOI or PDF."""
    esc = C.esc
    s = K.split(p['text'])
    u = p.get('url')
    if s:
        a, t, v = s
        title = t.strip().rstrip('.')
        ti = f'<a href="{esc(u)}">{esc(title)}</a>' if u else esc(title)
        body = (f'<span class="ti">{ti}</span> <span class="au">{C.mark_self(a.strip().rstrip(","))}</span> '
                f'<span class="ve">{venue_html(C, K.venue_clean(v)[1].strip())}</span>')
    else:
        body = f'<span class="ve">{C.pub_html(p)}</span>'
    meta = LABELS['kinds'][p['kind']] + (f' · {LABELS["ru"]}' if p['ru'] else '')
    get = ''
    if u:
        lab = 'pdf' if u.endswith('.pdf') else 'doi'
        get = f' <a class="get" href="{esc(u)}" aria-label="{lab.upper()}: {esc(title if s else "paper")}">{lab}</a>'
    return (f'<{tag} id="p{n}" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}" data-year="{p["year"]}">'
            f'<span class="no">{n}</span>{body} <span class="tail"><span class="kd">{meta}</span>{get}</span></{tag}>')


def home(C, ctx, out):
    esc = C.esc
    nums = numbered(C)
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS if t != 'Publications')
    # the short Now list, with the paper given its full item so that it is named
    paper = next(it for it in K.now_items(C) if K.ATC in it[1])
    now = ''.join(f'<li><span class="d">{d}</span> <span>{h}</span></li>'
                  for d, h in (paper if K.ATC in h else (d, h) for d, h in K.now_items(C, short=True)))
    areas = ''.join(f'<p class="run"><b>{esc(h)}.</b> {esc(t)}</p>' for h, t in AREAS)
    work = ''.join(
        f'<li><b>{esc(t)}</b><span class="yr">, {esc(y)}.</span> {nobr(esc(d))}'
        + (f' <a href="{u}">{esc(lab)}</a>' if u else '') + '</li>'
        for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    courses = ''.join(f'''<li><p class="ck">{esc(k)}</p>
<h3><a href="{u}">{esc(t)}</a></h3>
<p>{esc(b)}</p>
<p class="go"><a href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}<span aria-hidden="true">&nbsp;→</span></a></p></li>''' for k, t, b, u, go, key in K.courses(C))
    pos = ''.join(f'<li><b>{esc(r)}</b>, {esc(o)}<span class="yr">, {esc(y)}.</span> {nobr(esc(d))}</li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    recent = ''.join(entry(C, n, p) for n, p in nums[:5])
    mast = f'''<section class="page mast" aria-labelledby="name">
<figure class="portrait"><img src="photo-480.webp" width="480" height="640" alt="Alexey Paznikov"></figure>
<div class="text">
<h1 id="name">Alexey Paznikov</h1>
<p class="role"><span>Senior Research Fellow</span><span class="sep">, </span><span>National University of Singapore</span></p>
<p class="lede">I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run
on: performance engineering, compilers, MPI and multithreading. {nobr(K.LEDE_TAIL)}</p>
<ul class="links" aria-label="Contact and profiles">{links}</ul>
</div>
</section>'''
    body = '\n\n'.join([
        mast,
        sect('Now', 'now-h', f'<ul class="now">{now}</ul>', cls='now-sec'),
        sect('Research', 'research-h', areas, 'research'),
        sect('Selected work', 'work-h', f'<ul class="list">{work}</ul>', 'work'),
        sect('Teaching', 'teaching-h', f'''<ul class="courses">{courses}</ul>
<p class="run"><b>Courses taught.</b> {COURSES_TAUGHT}</p>
<p class="run"><b>Supervision.</b> {K.SUPERVISION}</p>''', 'teaching'),
        sect('Publications', 'pubs-h', f'''<ol class="biblio">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters<span aria-hidden="true">&nbsp;→</span></a></p>''', 'publications'),
        sect('Experience', 'exp-h', f'''<ul class="list">{pos}</ul>
<p class="run"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>''', 'experience'),
        sect('Funding and service', 'svc-h', f'''<details open><summary><span class="st">Research grants, as principal investigator</span> <span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span class="st">Program committees and editorial boards</span> <span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span class="st">Honours and awards</span> <span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>''', 'service'),
        sect('Contact', 'ct-h', f'''<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<ul class="links">{''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in K.CONTACT)}<li><a href="{K.CV}">CV (PDF)</a></li></ul>''', 'contact'),
    ])
    return shell(C, ctx, out, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body)


def publications(C, ctx, out):
    nums = numbered(C)
    c = K.counts(C)
    years = []
    for n, p in nums:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n, p))
    groups = '\n'.join(
        f'<section class="page sec year" id="y{y}" data-year="{y}" aria-labelledby="yh{y}"><h2 class="mh" id="yh{y}">{y if y else "undated"}</h2>'
        f'<div class="text"><ol class="biblio">{"".join(entry(C, n, p) for n, p in items)}</ol></div></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    kinds = ''.join(f'<button type="button" aria-pressed="{"true" if k == "all" else "false"}" data-v="{k}">{t} <span class="num">{c[k]}</span></button>'
                    for k, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="page mast pubs-mast" aria-labelledby="pt">
<div class="text">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first; numbered from 1 (the oldest) to {len(C.PUBS)} (the newest).
The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="search" aria-label="Filter publications">
<label for="q" class="sr-only">{LABELS['search']}</label>
<div class="qrow"><input id="q" type="search" placeholder="{LABELS['placeholder']}" autocomplete="off"><p id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</p></div>
<div class="seg" id="kind" role="group" aria-label="Kind">{kinds}</div>
<label class="en"><input type="checkbox" id="en"> English only <span class="num">{c['en']}</span></label>
</div>
</div>
</section>
{groups}
<section class="page sec" aria-label="No results" id="empty" hidden><div class="text">
<p>{LABELS['empty']}</p><p><button type="button" id="clear">{LABELS['clear']}</button></p></div></section>
'''
    return shell(C, ctx, out, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with search and filters.',
                 'publications.html', body, f'<script src="{ver(out, "pubs.js")}"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    css = (ASSETS / 'home.css').read_text(encoding='utf-8')
    dark = (f'@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ {DARK} }} }}\n'
            f':root[data-theme="dark"] {{ {DARK} }}')
    assert css.count('/*@dark*/') == 1
    (out / 'home.css').write_text(css.replace('/*@dark*/', dark), encoding='utf-8')
    shutil.copy2(ASSETS / 'pubs.js', out / 'pubs.js')
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx, out), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx, out), encoding='utf-8')

"""theme_proceedings.py: "Proceedings", the homepage typeset like the front matter of a paper. One centred reading
column; a title block (name, role and affiliation, profile links); sections numbered like a paper in a small firm
sans; dates, section numbers and reference numbers hang in the left margin so the text keeps one edge. Literata for
text and the name, Libre Franklin for headings and labels, one oxblood ink accent for links and numbers. The three
courses keep their own sites' accents as a thin hanging rule and in their diagrams, nothing louder. The photo hangs in
the left margin beside the name on wide screens and sits beside it inside the column on narrow ones."""
import hashlib
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'proceedings'
FILES = ('home.css', 'pubs.js')


def ver(name):
    # a content hash in the URL: Pages caches assets for 10 minutes, so a changed file gets a new URL
    return f'{name}?v={hashlib.sha256((ASSETS / name).read_bytes()).hexdigest()[:10]}'


def numbered(C):
    """Publications newest first; each gets a fixed reverse number [N]..[1], shared by both pages."""
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    n = len(order)
    return [(n - i, p) for i, p in enumerate(order)]


NAV = (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'), ('Publications', 'publications.html'),
       ('CV', K.CV), ('Contact', 'index.html#contact'))

SHELL_JS = '''<script>
(function(){var b=document.getElementById('theme'),r=document.documentElement;
function eff(){var a=r.getAttribute('data-theme');if(a)return a;return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
function lab(){var d=eff()==='dark';b.setAttribute('aria-label',d?'Switch to light theme':'Switch to dark theme');b.setAttribute('aria-pressed',d?'true':'false')}
b.addEventListener('click',function(){var n=eff()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('home-theme',n)}catch(e){}lab()});
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',lab)}catch(e){}lab();
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.setAttribute('data-was',d.open?'1':'0');d.open=true})});
addEventListener('afterprint',function(){document.querySelectorAll('details[data-was]').forEach(function(d){d.open=d.getAttribute('data-was')==='1'})});
})();
</script>'''


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for t, h in NAV)
    brand_cur = ' aria-current="page"' if current == 'index.html' else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/literata-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver('home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="runhead"><div class="col bar">
<a class="brand" href="index.html"{brand_cur}>Alexey Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme"><span class="mode-d">Dark</span><span class="mode-l">Light</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="col">
<p>Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{SHELL_JS}
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


# ---- course diagrams: Blueprint's three figures, redrawn in ink plus the course's one accent

def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="2" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="25 22 384 132" class="dg capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="3" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="148" class="code">p[16]</text></svg>')


def warp_diagram():
    x = lambda k: 26 + k * 12
    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="1.5" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="25 8 386 134" class="dg warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="48" class="lab">pass 1 · a()</text>{row(54, lambda k: k < 16, "on")}'
            f'<text x="26" y="104" class="lab">pass 2 · b()</text>{row(110, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 50V136" class="cut"/></svg>')


def fusion_diagram():
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 16}" class="{cls}t">{lab}</text>')
    return ('<svg viewBox="39 4 370 166" class="dg nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="18" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 56H196M84 98C140 98 150 62 196 60M84 140C140 140 150 104 196 102M248 68V86M248 110V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="132" rx="10" class="k"/>'
            '<text x="326" y="102" class="lab">one kernel</text></svg>')


DIAGRAMS = {'mem': capability_diagram, 'gpu': warp_diagram, 'nn': fusion_diagram}


# ---- building blocks

def section(n, sid, title, inner, cls=''):
    c = f' class="sec {cls}"' if cls else ' class="sec"'
    return (f'<section{c} id="{sid}" aria-labelledby="{sid}-h">\n'
            f'<h2 id="{sid}-h"><span class="no">{n}</span>{title}</h2>\n{inner}\n</section>')


def dated(rows, cls=''):
    """A list with hanging dates: rows of (date, inner html)."""
    items = ''.join(f'<li><span class="when">{d}</span><div class="what">{h}</div></li>' for d, h in rows)
    return f'<ol class="dated{" " + cls if cls else ""}">{items}</ol>'


def bib_item(C, n, p, tags=True):
    """One reference; with tags, its kind sits under the hanging number (after the entry on a phone)."""
    t = f'<span class="kind {p["kind"]}">{p["kind"]}</span>' if tags else ''
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">[{n}]</span>'
            f'<div class="ref">{C.pub_html(p)}</div>{t}</li>')


def url_label(s):
    """A link label like github.com/a/b-c: each path segment unbreakable, a break allowed after every slash."""
    return '/<wbr>'.join(f'<span class="seg">{seg}</span>' for seg in s.split('/'))


def home(C, ctx):
    esc = C.esc
    # Publications is left out of the profile line: the nav and section 4 already lead there
    links = ''.join(C.link(t, h) for t, h in C.LINKS if h != 'publications.html')
    now = dated(K.now_items(C), 'now-list')
    work = dated([(esc(y), f'<h3>{esc(t)}</h3> <span class="d">{esc(d)}</span>'
                   + (f' <a class="go" href="{u}">{url_label(esc(lab))}</a>' if u else ''))
                  for k, y, t, d, u, lab in C.WORK if k != 'tutorial'], 'work')
    courses = ''.join(f'''<article class="course {key}" aria-labelledby="c-{key}-h">
<header class="ch"><h3 id="c-{key}-h"><a href="{u}">{esc(t)}</a></h3>
<p class="kicker">{esc(k)}</p></header>
<p>{esc(b)}</p>
<figure class="fig">{DIAGRAMS[key]()}</figure>
<p class="cta"><a href="{u}">{esc(go)} <span aria-hidden="true">→</span></a></p>
</article>''' for k, t, b, u, go, key in K.courses(C))
    pos = dated([(esc(y), f'<h3>{esc(r)}</h3><span class="org">, {esc(o)}</span><p class="d">{esc(d)}</p>')
                 for y, r, o, d in C.POSITIONS], 'cv')
    recent = ''.join(bib_item(C, n, p, tags=False) for n, p in numbered(C)[:5])
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)

    research = '''<div class="areas">
<div class="area"><h3>Performance engineering</h3> <p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div class="area"><h3>HPC and MPI</h3> <p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div class="area"><h3>Multithreading</h3> <p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>'''
    teaching = f'''{courses}
<p class="runin"><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p class="runin"><b>Supervision.</b> {K.SUPERVISION}</p>'''
    pubs = f'''<ol class="bib">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters <span aria-hidden="true">→</span></a></p>'''
    exp = f'''{pos}
<p class="runin"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>'''
    service = f'''<details open><summary><span>Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>'''
    contact = f'''<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links(sep="")}</p>'''

    body = f'''
<div class="col">
<section class="titleblock" aria-labelledby="name">
<img class="photo" src="photo-480.webp" width="112" height="149" alt="Alexey Paznikov">
<div class="tb">
<h1 id="name">Alexey Paznikov</h1>
<p class="aff"><span>Senior Research Fellow</span> <span>National University of Singapore</span></p>
<nav class="profiles" aria-label="Profiles">{links}</nav>
</div>
</section>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>

<section class="sec now" aria-labelledby="now-h">
<h2 id="now-h">Now</h2>
{now}
</section>

{section(1, 'research', 'Research', research)}

{section(2, 'work', 'Selected work', work)}

{section(3, 'teaching', 'Teaching', teaching)}

{section(4, 'publications', 'Recent publications', pubs)}

{section(5, 'experience', 'Experience', exp)}

{section(6, 'service', 'Funding and service', service)}

{section(7, 'contact', 'Contact', contact)}
</div>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body)


def publications(C, ctx):
    nums = numbered(C)
    years = []
    for n, p in nums:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n, p))
    groups = ''.join(
        f'<section class="year" data-year="{y}" aria-labelledby="y{y}"><h2 id="y{y}">{y if y else "undated"}</h2>'
        f'<ol class="bib">{"".join(bib_item(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    cnt = K.counts(C)
    body = f'''
<div class="col">
<section class="titleblock pubs-title" aria-labelledby="pt">
<div class="tb"><h1 id="pt">Publications</h1></div>
</section>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first and numbered
from the newest. The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button>{'<button type="button" aria-pressed="false" data-v="preprint">Preprint</button>' if cnt['preprint'] else ''}</div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
<p id="none" class="none" hidden>No publications match these filters.</p>
{groups}
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, f'<script src="{ver("pubs.js")}"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in FILES:
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

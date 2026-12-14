"""theme_dossier.py: "Dossier", a two-pane professional profile.
FONTS (fixed): Inter (variable, opsz + wght, upright only) for everything, with tabular figures for dates and counts;
Source Code Pro only for the code in the course diagrams. Other variants must not reuse these faces.

Layout: a sticky identity pane on the left (photo, name, role, profile links, a section index that marks the section
on screen, a compact Now) and a centred document column on the right whose rows share one key column for dates and
short keys. Warm neutral greys and one deep-blue accent; the three courses keep their own sites' colours in the diagram
and the link to the course. On a phone the pane becomes a short header block (nothing sticky); on a phone or a short
laptop screen Now moves into the document, after the lede. The publications page keeps the pane, without Now, and adds
an index of years."""
import re
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'dossier'

# Small inline arrows: the latin font subset has no U+2192 or U+2197, so a glyph would fall back to another face.
ARROW = ('<svg class="ar" viewBox="0 0 12 12" width="11" height="11" aria-hidden="true">'
         '<path d="M1.5 6h8.5M6.8 2.8L10 6l-3.2 3.2"/></svg>')
OUT_ARROW = ('<svg class="ar" viewBox="0 0 12 12" width="10" height="10" aria-hidden="true">'
             '<path d="M3 9L9.2 2.8M4 2.8h5.2V8"/></svg>')
SUN = ('<svg class="sun" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
       '<path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/></svg>')
MOON = ('<svg class="moon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">'
        '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>')

# (id, index label) of the homepage sections, in page order
SECTIONS = [('research', 'Research'), ('work', 'Selected work'), ('teaching', 'Teaching'), ('publications', 'Publications'),
            ('experience', 'Experience'), ('service', 'Funding and service'), ('contact', 'Contact')]

LEDE = ('I work on making parallel programs fast and correct on the machines they actually run on: performance '
        'engineering, compilers, MPI and multithreading. ' + K.LEDE_TAIL)

AREAS = [('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and '
          'Clang transformations, profiling and instrumentation.'),
         ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, '
          'distributed data structures.'),
         ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional '
          'and non-volatile memory, OpenMP.')]

COURSES_TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel '
                  'Computing Technologies · Object-oriented Programming (C++).')

# Names that must not break at their hyphen. Inter's latin subset has no U+2011, so they are kept whole by a span.
UNBREAKABLE = ('RISC-V', 'x86-64')


def keep_whole(page):
    """Wrap the UNBREAKABLE names in a nowrap span, in text only (never inside a tag or an attribute)."""
    pat = re.compile('|'.join(map(re.escape, UNBREAKABLE)))
    parts = re.split(r'(<[^>]*>)', page)
    return ''.join(p if p.startswith('<') else pat.sub(lambda m: f'<span class="nw">{m.group(0)}</span>', p) for p in parts)


def newest(C):
    return sorted(C.PUBS, key=lambda p: -p['year'])


def by_year(C):
    years = []
    for p in newest(C):
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    return years


# ---- the three course diagrams (Blueprint's, unchanged in geometry; restyled in home.css to each course's colours)

def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="4" class="{"in" if k < 16 else "out"}"/>'
                    for k in range(19))
    return (f'<svg viewBox="0 0 420 150" class="capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="5" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="148" class="code">p[16]</text></svg>')


def warp_diagram():
    x = lambda k: 26 + k * 12

    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="2.5" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="0 0 420 150" class="warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="48" class="lab">pass 1 · a()</text>{row(54, lambda k: k < 16, "on")}'
            f'<text x="26" y="104" class="lab">pass 2 · b()</text>{row(110, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 50V136" class="cut"/></svg>')


def fusion_diagram():
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 16}" class="{cls}t">{lab}</text>')
    return ('<svg viewBox="30 4 380 166" class="nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="18" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 56H196M84 98C140 98 150 62 196 60M84 140C140 140 150 104 196 102M248 68V86M248 110V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="132" rx="12" class="k"/>'
            '<text x="326" y="102" class="lab">one kernel</text></svg>')


DIAGRAMS = {'mem': capability_diagram, 'gpu': warp_diagram, 'nn': fusion_diagram}


# ---- shell: the identity pane and the document pane

def now_block(C, hid, cls):
    now = ''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d, h in K.now_items(C, short=True))
    return f'<section class="now {cls}" aria-labelledby="{hid}"><h2 id="{hid}">Now</h2><dl>{now}</dl></section>'


def pane(C, page):
    """The identity pane. On the homepage the name is the h1, the index points at the sections on this page and Now
    closes the pane. On the publications page the name links home, the index points back into the homepage, a year
    index follows, and there is no Now (its heading would come before the page's h1)."""
    esc = C.esc
    home = page == 'index.html'
    name = '<span>Alexey</span> <span>Paznikov</span>'
    name = (f'<h1 class="name" id="name">{name}</h1>' if home
            else f'<p class="name"><a href="index.html">{name}</a></p>')
    # the index carries Publications, so the profile links leave it out
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS if h != 'publications.html')
    items = []
    for sid, lab in SECTIONS:
        if sid == 'publications':
            ct = f'<span class="ct">{len(C.PUBS)}</span>'
            items.append(f'<li><a href="#publications">{lab}{ct}</a></li>' if home else
                         f'<li><a href="publications.html" aria-current="page">{lab}{ct}</a></li>')
        else:
            items.append(f'<li><a href="{"" if home else "index.html"}#{sid}">{esc(lab)}</a></li>')
    extra = now_block(C, 'now-h', 'now-pane') if home else (
        '<nav class="years" aria-label="Years"><ol>'
        + ''.join(f'<li><a href="#y{y}">{y if y else "undated"}</a></li>' for y, _ in by_year(C)) + '</ol></nav>')
    return f'''<aside class="pane{'' if home else ' pane-pubs'}" aria-label="Profile">
<div class="pane-in">
<div class="id">
<img class="photo" src="photo-480.webp" width="72" height="96" alt="Alexey Paznikov">
{name}
<p class="role"><span class="pos">Senior Research Fellow</span> <span class="org">National University of Singapore</span></p>
</div>
<nav class="links" aria-label="Profiles"><ul>{links}</ul></nav>
<nav class="index" aria-label="Sections"><ol>{"".join(items)}</ol></nav>
{extra}
</div>
</aside>'''


HEAD_JS = ("<script>document.documentElement.classList.add('js');try{var t=localStorage.getItem('home-theme');"
           "if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")

# Theme toggle as in Monograph's shell (system setting by default, explicit choice stored as home-theme); print opens the
# <details> and restores them afterwards; the pane's in-page links (sections, or years) mark the last target whose top
# has passed 35% of the window (the first one before any has), and the last one when the page is scrolled to the end.
TAIL_JS = '''<script>
(function(){var b=document.getElementById('theme'),r=document.documentElement;
function eff(){var a=r.getAttribute('data-theme');if(a)return a;return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
function lab(){b.setAttribute('aria-label',eff()==='dark'?'Switch to light theme':'Switch to dark theme')}
b.addEventListener('click',function(){var n=eff()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('home-theme',n)}catch(e){}lab()});
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',lab)}catch(e){}lab();
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.setAttribute('data-was',d.open?'1':'0');d.open=true})});
addEventListener('afterprint',function(){document.querySelectorAll('details[data-was]').forEach(function(d){d.open=d.getAttribute('data-was')==='1'})});
var links=Array.prototype.slice.call(document.querySelectorAll('.pane nav a[href^="#"]'));if(!links.length)return;
var secs=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}),busy=false;
function mark(){busy=false;var line=innerHeight*0.35,cur=-1,last=-1,d=document.documentElement;
secs.forEach(function(s,i){if(!s||s.hidden)return;last=i;if(s.getBoundingClientRect().top<=line)cur=i});
var first=-1;secs.forEach(function(s,i){if(first<0&&s&&!s.hidden)first=i});if(cur<0)cur=first;
if(cur>=0&&innerHeight+scrollY>=d.scrollHeight-4)cur=last;
links.forEach(function(a,i){if(i===cur)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}
addEventListener('scroll',function(){if(!busy){busy=true;requestAnimationFrame(mark)}},{passive:true});addEventListener('resize',mark);
addEventListener('input',function(){setTimeout(mark,0)});addEventListener('click',function(){setTimeout(mark,0)});mark();
})();
</script>'''


def shell(C, ctx, title, desc, page, body, extra_js=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
{HEAD_JS}
<link rel="preload" href="fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<div class="frame">
{pane(C, page)}
<main id="main" class="doc"><div class="doc-in">
<button class="mode" type="button" id="theme" aria-label="Switch to dark theme">{MOON}{SUN}</button>
<div class="doc-body">
{body}
<footer class="foot"><p>Last updated December 2026 · <a href="https://github.com/apaznikov">github.com/apaznikov</a></p></footer>
</div>
</div></main>
</div>
{TAIL_JS}
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def sec(sid, title, inner):
    return (f'<section class="sec" id="{sid}" aria-labelledby="{sid}-h">'
            f'<h2 id="{sid}-h">{title}</h2>\n{inner}\n</section>')


def key(*parts):
    """The key column of a row: a date (tabular figures), then optional smaller keys."""
    first, rest = parts[0], parts[1:]
    return '<div class="k">' + f'<span class="yr">{first}</span>' + ''.join(f'<span class="kind">{r}</span>' for r in rest) + '</div>'


# ---- homepage

def work_rows(C):
    esc = C.esc
    out = []
    for k, y, t, d, u, lab in C.WORK:
        if k == 'tutorial':          # the courses have their own section
            continue
        go = (f'<a class="url" href="{u}" aria-label="{esc(t)}: {esc(lab)}">{esc(lab)}{OUT_ARROW}</a>' if u else '')
        out.append(f'<li>{key(esc(y))}<div class="v"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>{go}</li>')
    return '<ol class="rows work">' + ''.join(out) + '</ol>'


def course_entries(C):
    esc = C.esc
    out = []
    for kick, t, blurb, u, go, k in K.courses(C):
        kind, _, year = kick.rpartition(' · ')
        out.append(f'''<article class="course {k}">
{key(esc(year))}
<div class="v">
<p class="ckind">{esc(kind)}</p>
<h3>{esc(t)}</h3>
<p>{esc(blurb)}</p>
</div>
<a class="go" href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}{ARROW}</a>
<figure class="fig">{DIAGRAMS[k]()}</figure>
</article>''')
    return '<div class="courses">' + ''.join(out) + '</div>'


def pub_row(C, p, badge=False):
    b = ''
    if badge and p['kind'] == 'preprint':
        b = ' <span class="badge">preprint</span>'
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}">{key(p["year"] or "")}'
            f'<div class="v"><p class="cite">{C.pub_html(p)}{b}</p></div></li>')


def home(C, ctx):
    esc = C.esc
    areas = ''.join(f'<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in AREAS)
    recent = ''.join(pub_row(C, p) for p in newest(C)[:5])
    pos = ''.join(f'<li>{key(esc(y))}<div class="v"><h3>{esc(r)}</h3>'
                  f'<p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>' for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    body = f'''
<p class="lede">{esc(LEDE)}</p>
{now_block(C, 'now-doc-h', 'now-doc')}

{sec('research', 'Research', f'<div class="areas">{areas}</div>')}

{sec('work', 'Selected work', work_rows(C))}

{sec('teaching', 'Teaching', course_entries(C) + f"""
<dl class="kv">
<div><dt>Courses taught</dt><dd>{COURSES_TAUGHT}</dd></div>
<div><dt>Supervision</dt><dd>{K.SUPERVISION}</dd></div>
</dl>""")}

{sec('publications', 'Recent publications', f"""<ol class="rows pubs">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>""")}

{sec('experience', 'Experience', f"""<ol class="rows cv">{pos}</ol>
<dl class="kv"><div><dt>Education</dt><dd>Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</dd></div></dl>""")}

{sec('service', 'Funding and service', f"""
<details open><summary><span class="t">Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span class="t">Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span class="t">Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>""")}

{sec('contact', 'Contact', f"""<dl class="kv">
<div><dt>Email</dt><dd><a class="mail" href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></dd></div>
<div><dt>Profiles</dt><dd>{K.contact_links()}</dd></div>
<div><dt>CV</dt><dd><a href="{K.CV}">CV (PDF)</a></dd></div>
</dl>""")}
'''
    return keep_whole(shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers '
                            'and parallel systems; data-race detection.', 'index.html', body))


# ---- publications page

def publications(C, ctx):
    groups = ''.join(
        f'<section class="year" id="y{y}" data-year="{y}" aria-labelledby="y{y}-h">'
        f'<h2 id="y{y}-h">{y if y else "undated"}</h2>'
        f'<ol class="rows pubs">{"".join(pub_row(C, p, badge=True) for p in items)}</ol></section>'
        for y, items in by_year(C))
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    body = f'''
<header class="page-h">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first. The 2020
online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button><button type="button" aria-pressed="false" data-v="preprint">Preprint</button></div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</header>
<div class="bib">{groups}</div>
<p class="empty" id="empty" hidden>No publications match these filters.</p>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.',
                 'publications.html', body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

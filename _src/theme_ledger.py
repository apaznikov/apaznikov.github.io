"""theme_ledger.py: "Ledger", the homepage set like an annual or technical report: a compact title block (name, a
key-value table, the photo), then every list as a ruled table. Hairlines only, no boxes; tabular figures throughout;
near-black on white with one cobalt accent. Every table shares one first column (years, with the kind as a small
second line), so values line up down the whole page. The three courses keep their own sites' colours, quietly: the
title, the link and the course's diagram.

FONTS (fixed): Source Sans 3 (variable wght 200-900, roman + italic, latin subset; its default figures are tabular,
so every year column lines up without a feature switch). No webfont mono: the few code strings inside the course
diagrams use the system monospace. Other variants should not reuse Source Sans 3.

Tables carry explicit ARIA roles (table, rowgroup, row, columnheader, rowheader, cell): narrow screens restyle their
rows as blocks or grids, and some browsers (Safari) drop the implicit table semantics when they do."""
import shutil
import homekit as K
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'ledger'

NAV = (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'), ('Publications', 'publications.html'),
       ('CV', K.CV), ('Contact', 'index.html#contact'))

# Copied from the Monograph theme, character for character (the research areas, the courses-taught line, the lede).
AREAS = [('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and '
          'Clang transformations, profiling and instrumentation.'),
         ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed '
          'data structures.'),
         ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and '
          'non-volatile memory, OpenMP.')]
COURSES_TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel '
                  'Computing Technologies · Object-oriented Programming (C++).')
LEDE = ('I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run on: '
        'performance engineering, compilers, MPI and multithreading. ' + K.LEDE_TAIL)
EDUCATION = ('Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010), Siberian State University of '
             'Telecommunications and Information Sciences, Novosibirsk.')
# Written for this theme (not in the shared sources): column headers, row keys, the colophon, the empty-filter message.
EMPTY = 'No publication matches these filters.'


# ---- table markup with explicit roles
def td(html, cls=''):
    return f'<td role="cell"{f" class=\"{cls}\"" if cls else ""}>{html}</td>'


def rh(html, cls=''):
    return f'<th scope="row" role="rowheader"{f" class=\"{cls}\"" if cls else ""}>{html}</th>'


def tr(*cells, cls=''):
    return f'<tr role="row"{f" class=\"{cls}\"" if cls else ""}>{"".join(cells)}</tr>'


def table(cls, rows, head=None, cols=None, caption=None, labelledby=None):
    """head: [(text, cls)]; an empty text gives a blank header cell. cols: one class per <col>."""
    cid = f'{cls}-cap'
    out = f'<table class="tbl {cls}" role="table" aria-labelledby="{cid if caption else labelledby}">'
    if caption:
        out += f'<caption><h3 id="{cid}">{caption}</h3></caption>'
    if cols:
        out += '<colgroup>' + ''.join(f'<col{f" class=\"{c}\"" if c else ""}>' for c in cols) + '</colgroup>'
    if head:
        out += ('<thead role="rowgroup"><tr role="row">' + ''.join(
            f'<th scope="col" role="columnheader"{f" class=\"{c}\"" if c else ""}>'
            + (t if t else '<span class="sr-only">Figure</span>') + '</th>' for t, c in head) + '</tr></thead>')
    return out + f'<tbody role="rowgroup">{"".join(rows)}</tbody></table>'


def meta(main, sub=''):
    """The shared first column: a date or year range, and the kind as a small second line."""
    return f'{main}<span class="kind">{sub}</span>' if sub else main


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for t, h in NAV)
    home_cur = ' aria-current="page"' if current == 'index.html' else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/ssans3-roman-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="wrap bar">
<a class="brand" href="index.html"{home_cur}>Alexey Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme"><span class="mode-l">Light</span><span class="mode-d">Dark</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap"><div class="foot-in">
<p>Alexey Paznikov · Last updated December 2026</p>
<p>Set in Source Sans 3 · <a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></div></footer>
<script>
(function(){{var b=document.getElementById('theme'),r=document.documentElement;
function eff(){{var a=r.getAttribute('data-theme');if(a)return a;return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}}
b.addEventListener('click',function(){{var n=eff()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{{localStorage.setItem('home-theme',n)}}catch(e){{}}}});
addEventListener('beforeprint',function(){{document.querySelectorAll('details').forEach(function(d){{d.setAttribute('data-was',d.open?'1':'0');d.open=true}})}});
addEventListener('afterprint',function(){{document.querySelectorAll('details[data-was]').forEach(function(d){{d.open=d.getAttribute('data-was')==='1'}})}});
}})();
</script>
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def sec_head(title, hid, aside=''):
    """A section header: a full-width rule with the label on it, and an optional right-hand link."""
    return f'<div class="sh"><h2 id="{hid}">{title}</h2>{aside}</div>'


# ---- the course diagrams, from theme_blueprint.py (real course content). Each viewBox is cropped to its drawing so
# the three figures start flush with their column; home.css restyles them in one hue per course plus the page ink.
def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="3" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="24 0 388 150" class="capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="4" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="148" class="code">p[16]</text></svg>')


def warp_diagram():
    x = lambda k: 26 + k * 12
    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="2" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="24 0 388 150" class="warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="48" class="lab">pass 1 · a()</text>{row(54, lambda k: k < 16, "on")}'
            f'<text x="26" y="104" class="lab">pass 2 · b()</text>{row(110, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 50V136" class="cut"/></svg>')


def fusion_diagram():
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 16}" class="{cls}t">{lab}</text>')
    return ('<svg viewBox="38 4 374 166" class="nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="18" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 56H196M84 98C140 98 150 62 196 60M84 140C140 140 150 104 196 102M248 68V86M248 110V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="132" rx="10" class="k"/>'
            '<text x="326" y="102" class="lab">one kernel</text></svg>')


DIAGRAMS = {'mem': capability_diagram, 'gpu': warp_diagram, 'nn': fusion_diagram}


def recent(C, n=5):
    return sorted(C.PUBS, key=lambda p: -p['year'])[:n]


def ruled_list(items):
    return '<ol class="rows">' + ''.join(f'<li><span class="m">{i}</span></li>' for i in items) + '</ol>'


def m(html):
    """A cell's content held to the reading measure: max-width does not act on a table cell itself."""
    return f'<div class="m">{html}</div>'


def home(C, ctx):
    esc = C.esc
    # the nav carries Publications, so the profile row keeps to the outside profiles, the address and the CV
    links = ' '.join(C.link(t, h) for t, h in C.LINKS if h != 'publications.html')

    now = table('t-now', [tr(td(d, 'd'), td(m(h))) for d, h in K.now_items(C)], cols=['c-d', ''], labelledby='now-h')

    areas = table('t-areas', [tr(rh(esc(a)), td(m(esc(t)))) for a, t in AREAS], cols=['c-area', ''],
                  labelledby='research-h')

    def golink(t, u, lab):
        return f'<a href="{u}" aria-label="{esc(t)}: {esc(lab)}">{esc(lab)}</a>'
    work = table('t-work', [
        tr(td(meta(esc(y), esc(k.capitalize())), 'd'), rh(esc(t), 'p'),
           td(esc(d) + (f'<span class="lk-in">{golink(t, u, lab)}</span>' if u else ''), 'desc'),
           td(golink(t, u, lab) if u else '', 'lk'))
        for k, y, t, d, u, lab in C.WORK if k != 'tutorial'],
        cols=['c-d', 'c-p', '', 'c-lk'], caption='Selected work')

    # Teaching: each row is a small grid (year | course | figure, with the link under the course text); below 1000 px
    # the figure comes before the link. The format ("Interactive course") is a kicker over the title.
    crs_rows = []
    for kicker, t, blurb, u, go, key in K.courses(C):
        fmt, _, yr = kicker.partition(' · ')
        crs_rows.append(tr(
            td(esc(yr), 'd'),
            td(f'<span class="kick">{esc(fmt)}</span><h3><a href="{u}">{esc(t)}</a></h3><p>{esc(blurb)}</p>', 'c'),
            td(DIAGRAMS[key](), 'fig'),
            td(f'<a class="go" href="{u}" aria-label="{esc(t)}: {esc(go)}">{esc(go)}</a>', 'goc'), cls=f'crs {key}'))
    courses = table('t-crs', crs_rows, labelledby='teaching-h')

    pubs = table('t-pubs', [tr(td(str(p['year']), 'd'), td(p['kind'].capitalize(), 'k'), td(m(C.pub_html(p)), 't'))
                            for p in recent(C)], cols=['c-d', 'c-k', ''], labelledby='pubs-h')

    exp = table('t-exp', [tr(td(esc(y), 'd'), rh(f'{esc(r)}<span class="sub">{esc(d)}</span>', 'p'), td(esc(o), 'org'))
                          for y, r, o, d in C.POSITIONS],
                head=[('Years', 'd'), ('Position', 'p'), ('Institution', 'org')], cols=['c-d', '', 'c-org'],
                labelledby='exp-h')

    def block(title, items, open_=False):
        return (f'<details{" open" if open_ else ""}><summary><span class="lab">{title}</span>'
                f'<span class="ct">{len(items)}</span></summary>{ruled_list(esc(i) for i in items)}</details>')

    body = f'''
<section class="wrap" aria-labelledby="name"><div class="tb">
<h1 id="name">Alexey Paznikov</h1>
<p class="lede">{LEDE}</p>
<table class="kv">
<tr><th scope="row">Position</th><td>Senior Research Fellow</td></tr>
<tr><th scope="row">Institution</th><td>National University of Singapore</td></tr>
<tr><th scope="row">Profiles</th><td class="links">{links}</td></tr>
</table>
<figure class="photo"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
</div></section>

<section class="wrap sec" id="now" aria-labelledby="now-h">
{sec_head('Now', 'now-h')}
{now}
</section>

<section class="wrap sec" id="research" aria-labelledby="research-h">
{sec_head('Research', 'research-h')}
{areas}
{work}
</section>

<section class="wrap sec" id="teaching" aria-labelledby="teaching-h">
{sec_head('Teaching', 'teaching-h')}
{courses}
<table class="kv kv-foot">
<tr><th scope="row">Courses taught</th><td>{m(esc(COURSES_TAUGHT))}</td></tr>
<tr><th scope="row">Supervision</th><td>{m(K.SUPERVISION)}</td></tr>
</table>
</section>

<section class="wrap sec" id="publications" aria-labelledby="pubs-h">
{sec_head('Recent publications', 'pubs-h', f'<a class="aside" href="publications.html">All {len(C.PUBS)} publications, with search and filters</a>')}
{pubs}
</section>

<section class="wrap sec" id="experience" aria-labelledby="exp-h">
{sec_head('Experience', 'exp-h')}
{exp}
<table class="kv kv-foot">
<tr><th scope="row">Education</th><td>{m(esc(EDUCATION) + f' <a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.')}</td></tr>
</table>
</section>

<section class="wrap sec" id="service" aria-labelledby="svc-h">
{sec_head('Funding and service', 'svc-h')}
{block('Research grants, as principal investigator', C.GRANTS, True)}
{block('Program committees and editorial boards', C.COMMITTEES)}
{block('Honours and awards', C.HONORS)}
</section>

<section class="wrap sec" id="contact" aria-labelledby="ct-h">
{sec_head('Contact', 'ct-h')}
<table class="kv kv-contact">
<tr><th scope="row">Email</th><td><a class="mail" href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></td></tr>
<tr><th scope="row">Profiles</th><td class="links">{K.contact_links(' ')}</td></tr>
<tr><th scope="row">CV</th><td><a href="{K.CV}">CV (PDF)</a></td></tr>
</table>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body)


def publications(C, ctx):
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    years = []
    for p in order:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)

    def row(p):
        # every row carries its year (for screen readers and for filtering); the CSS shows it on the first visible row
        return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}" role="row">'
                f'<span class="d" role="cell">{p["year"] or "undated"}</span>'
                f'<span class="k" role="cell"><span class="badge b-{p["kind"]}">{p["kind"].capitalize()}</span></span>'
                f'<span class="t" role="cell"><span class="m">{C.pub_html(p)}</span></span></li>')
    groups = ''.join(f'<ol class="year" role="rowgroup" data-year="{y}">' + ''.join(row(p) for p in items) + '</ol>'
                     for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    n = K.counts(C)
    seg = ''.join(f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-v="{v}">{t}'
                  f'<span class="n">{n[v]}</span></button>'
                  for v, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="wrap" aria-labelledby="pt"><div class="tb pubs-tb">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first. The 2020
online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
</div></section>
<section class="wrap sec plist" aria-labelledby="pt">
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off">
<div class="seg" id="kind" role="group" aria-label="Kind">{seg}</div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
<div class="ptable" role="table" aria-label="Publications, newest first">
<div class="phead" role="rowgroup"><div role="row"><span class="d" role="columnheader">Year</span><span class="k" role="columnheader">Type</span><span role="columnheader">Title, authors, venue</span></div></div>
{groups}
</div>
<p class="empty" id="empty" hidden>{EMPTY}</p>
</section>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

"""theme_feature.py: "Feature", the homepage set as a long-form magazine profile. The opener is an art-directed
spread: a tritone portrait (ink-blue shadows, plum and coral mid-tones, a saffron field) bleeding off the left edge,
the name in Bricolage Grotesque beside it, the lede in Newsreader with a drop cap. Under it a "by the numbers" band
on ink-blue: five figures computed from the content, each a link to its evidence and each with a small data glyph
drawn from the same records (papers per year, the speed-up, the three courses, the students, the positions).
Sections open with big coloured numerals; one pull quote repeats the lede. The palette is ultramarine ink, vermilion
and saffron on warm paper, with a deep-night dark mode; the three course cards keep their own sites' colours and
title faces."""
import hashlib
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'feature'
FILES = ('home.css', 'pubs.js', 'portrait.webp')

ARROW = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
         '<path d="M2 8h11M9 3.5 13.5 8 9 12.5"/></svg>')
ARROW_NE = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
            '<path d="M4 12 12 4M5.5 4H12v6.5"/></svg>')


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
<meta name="color-scheme" content="light dark">
{K.HEAD_JS}
<link rel="preload" href="fonts/bricolage-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/newsreader-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver('home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="masthead"><div class="wrap bar">
<a class="brand" href="index.html"{brand_cur}>Alexey Paznikov</a>
<nav class="site" aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme"><span class="dot" aria-hidden="true"></span><span class="mode-d">Dark</span><span class="mode-l">Light</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="wrap">
<p>Set in Bricolage Grotesque and Newsreader; each course keeps its own title face. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{K.TOGGLE_JS}
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


# ---- course diagrams: Blueprint's three figures (viewBoxes trimmed), coloured by each course card

def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="2" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="16 22 400 134" class="dg capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="3" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="150" class="code">p[16]</text></svg>')


def warp_diagram():
    x = lambda k: 26 + k * 12
    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="1.5" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="16 6 400 138" class="dg warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="48" class="lab">pass 1 · a()</text>{row(54, lambda k: k < 16, "on")}'
            f'<text x="26" y="104" class="lab">pass 2 · b()</text>{row(110, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 50V136" class="cut"/></svg>')


def fusion_diagram():
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 16}" class="{cls}t">{lab}</text>')
    return ('<svg viewBox="30 4 400 166" class="dg nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="18" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 56H196M84 98C140 98 150 62 196 60M84 140C140 140 150 104 196 102M248 68V86M248 110V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="132" rx="10" class="k"/>'
            '<text x="326" y="102" class="lab">one kernel</text></svg>')


DIAGRAMS = {'mem': capability_diagram, 'gpu': warp_diagram, 'nn': fusion_diagram}


# ---- by the numbers: every figure and glyph is computed from C and K

def start_year(y):
    return int(y[:4])


def stats(C):
    years = [p['year'] for p in C.PUBS if p['year']]
    y0, y1 = min(years), max(years)
    per = {y: years.count(y) for y in range(y0, y1 + 1)}
    top = max(per.values())
    gap, h = 2.4, 34
    bw = (150 + gap) / (max(years) - min(years) + 1) - gap  # the glyph is drawn at 150 user units = 150 px, so its labels stay 11 px
    bars = ''.join(
        (f'<rect x="{i * (bw + gap):.1f}" y="{h - 2 - n / top * (h - 4):.1f}" width="{bw:.2f}" height="{n / top * (h - 4):.1f}" rx="1" class="g1"/>'
         if n else f'<rect x="{i * (bw + gap):.1f}" y="{h - 3}" width="{bw:.2f}" height="1" class="g0"/>')
        for i, (y, n) in enumerate(per.items()))
    wid = len(per) * (bw + gap) - gap
    g_pubs = (f'<svg class="glyph" viewBox="0 0 {wid:.0f} {h + 12}" aria-hidden="true" focusable="false">{bars}'
              f'<text x="0" y="{h + 11}" class="gt">{y0}</text><text x="{wid:.0f}" y="{h + 11}" class="gt" text-anchor="end">{y1}</text></svg>')

    g_speed = ('<svg class="glyph" viewBox="0 0 150 46" aria-hidden="true" focusable="false">'
               '<rect x="0" y="6" width="64" height="9" rx="1.5" class="g0b"/><text x="70" y="14" class="gt">1×</text>'
               '<rect x="0" y="25" width="121.6" height="9" rx="1.5" class="g1"/><text x="127" y="33" class="gt">1.9×</text></svg>')

    # each course as a tiny version of its own diagram, in its own colour: nn a fused kernel, gpu a divergent warp,
    # mem a capability's bounds with the refused access
    nn = ('<g class="gc nn"><rect x="1" y="5" width="34" height="34" rx="4" class="fr"/>'
          + ''.join(f'<rect x="7" y="{10 + k * 9}" width="22" height="6" rx="3"/>' for k in range(3)) + '</g>')
    gpu = ('<g class="gc gpu">' + ''.join(f'<rect x="{56 + k * 5}" y="{10 + r * 15}" width="4" height="11" rx=".8"'
                                         f'{"" if (k < 4) == (r == 0) else " class=\"off\""}/>' for r in (0, 1) for k in range(8)) + '</g>')
    mem = ('<g class="gc mem"><path d="M108 9V5H140V9" class="br"/>'
           + ''.join(f'<rect x="{108 + k * 6.6:.1f}" y="13" width="5.2" height="14" rx=".8"/>' for k in range(5))
           + '<rect x="141.2" y="12" width="6.6" height="16" rx="1" class="ref"/><path d="M144.5 40V32" class="ref-l"/></g>')
    g_courses = f'<svg class="glyph" viewBox="0 0 150 46" aria-hidden="true" focusable="false">{nn}{gpu}{mem}</svg>'

    dots = ''.join(f'<circle cx="{3 + (i % 15) * 8}" cy="{8 + (i // 15) * 9}" r="2.4" class="g0d"/>' for i in range(30))
    dots += ''.join(f'<circle cx="{3 + i * 11}" cy="34" r="3.6" class="g1"/>' for i in range(3))
    dots += '<text x="124" y="13" class="gt">+</text>'
    g_students = f'<svg class="glyph" viewBox="0 0 150 46" aria-hidden="true" focusable="false">{dots}</svg>'

    starts = [start_year(y) for y, *_ in C.POSITIONS]
    a0, a1 = min(starts), y1
    W = 150
    sx = lambda y: (y - a0) / (a1 + 1 - a0) * W
    spans = []
    for i, (y, role, org, _) in enumerate(C.POSITIONS):
        s = start_year(y)
        e = int(y[5:9]) if len(y) >= 9 and y[5:9].isdigit() else (a1 if y.endswith('–') else s)
        spans.append(f'<rect x="{sx(s):.1f}" y="{2 + i * 6}" width="{max(sx(e + 1) - sx(s), 3):.1f}" height="3.2" rx="1" class="{"g1" if i == 0 else "g0b"}"/>')
    g_years = (f'<svg class="glyph" viewBox="0 0 {W} 50" aria-hidden="true" focusable="false">{"".join(spans)}'
               f'<text x="0" y="49" class="gt">{a0}</text><text x="{W}" y="49" class="gt" text-anchor="end">{a1}</text></svg>')

    n_pos = len(C.POSITIONS)
    words = {6: 'six', 5: 'five', 7: 'seven', 8: 'eight'}
    return [
        ('publications.html', '', str(len(C.PUBS)), f'publications, {y0}–{y1}: journals, conferences and a preprint', g_pubs),
        (K.ATC, 'up to', '1.9×', 'faster data-race detection with ThreadSanitizer (ACM SIGOPS ATC 2026)', g_speed),
        ('#teaching', '', str(len(K.courses(C))), 'interactive courses: neural-network compilers, GPUs, memory safety', g_courses),
        ('#supervision', '', '30+', 'bachelor and master students supervised, and 3 PhD students', g_students),
        ('#experience', '', str(a1 - a0), f'years in research and industry positions, {a0}–{a1}: {words.get(n_pos, n_pos)} appointments', g_years),
    ]


# ---- building blocks

def opener(n, sid, title, tone, inner, fig, unit, cls=''):
    """A section with a magazine opener: the section's own figure in a colour block, the number and title beside it."""
    c = f'sec {tone}' + (f' {cls}' if cls else '')
    return (f'<section class="{c}" id="{sid}" aria-labelledby="{sid}-h">\n<div class="wrap">\n'
            f'<header class="sec-h"><div class="sec-t"><span class="sec-n">{n:02d}</span><h2 id="{sid}-h">{title}</h2></div>'
            f'<p class="sec-fig"><b>{fig}</b> <span>{unit}</span></p></header>\n'
            f'{inner}\n</div>\n</section>')


def bib_item(C, n, p, tags=True):
    t = (f'<span class="kind {p["kind"]}">{p["kind"]}</span>' + ('<span class="kind ru">in Russian</span>' if p['ru'] else '')) if tags else ''
    tg = f'<p class="tags">{t}</p>' if t else ''
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">{n}</span>'
            f'<div class="ref"><p>{C.pub_html(p)}</p>{tg}</div></li>')


def url_label(s):
    """A link label like github.com/a/b-c: each path segment unbreakable, a break allowed after every slash."""
    return '/<wbr>'.join(f'<span class="us">{seg}</span>' for seg in s.split('/'))


def home(C, ctx):
    esc = C.esc
    links = ''.join(C.link(t, h) for t, h in C.LINKS if h != 'publications.html')
    band = ''.join(
        f'<li><a class="stat" href="{h}">'
        f'<span class="fig">{f"<small>{pre}</small> " if pre else ""}{fig}</span>'
        f'<span class="lbl">{esc(lbl)}</span>{g}</a></li>'
        for h, pre, fig, lbl, g in stats(C))
    now = ''.join(f'<li><span class="when">{d}</span><p>{h}</p></li>' for d, h in K.now_items(C))

    areas = [('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.'),
             ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.'),
             ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.')]
    areas_html = ''.join(f'<div class="area a{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(areas))
    work = ''.join(
        f'<li><span class="yr">{esc(y)}</span><h3>{esc(t)}</h3><p>{esc(d)}</p>'
        + (f'<a class="go" href="{u}">{url_label(esc(lab))}{ARROW_NE}</a>' if u else '')
        + '</li>' for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    n_work = len([w for w in C.WORK if w[0] != 'tutorial'])
    race = next(w for w in C.WORK if w[4] == K.ATC)
    quote, _, src = race[3].rstrip('.').partition(' (')
    research = f'''<div class="areas">{areas_html}</div>
<figure class="pull"><blockquote><p>{esc(quote)}.</p></blockquote><figcaption>{esc(race[2])}, <a href="{race[4]}">{esc(src.rstrip(')'))}</a></figcaption></figure>
<h3 class="sub">Selected work</h3>
<ol class="work">{work}</ol>'''

    courses = ''.join(f'''<article class="course {key}" aria-labelledby="c-{key}-h">
<div class="cover"><p class="kicker">{esc(k)}</p><figure class="fig">{DIAGRAMS[key]()}</figure></div>
<div class="cbody"><h3 id="c-{key}-h"><a href="{u}">{esc(t)}</a></h3>
<p>{esc(b)}</p>
<p class="cta"><a href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}{ARROW}</a></p></div>
</article>''' for k, t, b, u, go, key in K.courses(C))
    teaching = f'''<div class="courses">{courses}</div>
<div class="runins">
<p><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p id="supervision"><b>Supervision.</b> {K.SUPERVISION}</p>
</div>'''

    recent = ''.join(bib_item(C, n, p, tags=False) for n, p in numbered(C)[:5])
    pubs = f'''<ol class="bib recent">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>'''

    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    exp = f'''<ol class="cv">{pos}</ol>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>'''

    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    service = f'''<div class="box">
<details open><summary><span class="ct">{len(C.GRANTS)}</span><span class="st">Research grants, as principal investigator</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span class="ct">{len(C.COMMITTEES)}</span><span class="st">Program committees and editorial boards</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span class="ct">{len(C.HONORS)}</span><span class="st">Honours and awards</span></summary><ul class="plain">{hon}</ul></details>
</div>'''
    contact = f'''<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links(sep="")}</p>'''

    body = f'''
<section class="spread" aria-labelledby="name">
<figure class="portrait"><img src="{ver('portrait.webp')}" width="480" height="504" alt="Alexey Paznikov"></figure>
<div class="standfirst">
<p class="kicker"><span>Senior Research Fellow</span> <span>National University of Singapore</span></p>
<h1 id="name">Alexey Paznikov</h1>
<p class="lede"><span class="lead">I work on making parallel programs fast and correct</span> on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<nav class="profiles" aria-label="Profiles">{links}</nav>
</div>
</section>

<section class="numbers" aria-labelledby="num-h">
<div class="wrap">
<h2 id="num-h">By the numbers</h2>
<ol class="stats">{band}</ol>
</div>
</section>

<section class="now" aria-labelledby="now-h">
<div class="wrap">
<h2 id="now-h">Now</h2>
<ol class="now-list">{now}</ol>
</div>
</section>

{opener(1, 'research', 'Research', 't-verm', research, n_work, 'projects')}

{opener(2, 'teaching', 'Teaching', 't-blue', teaching, len(K.courses(C)), 'courses')}

{opener(3, 'publications', 'Recent publications', 't-saff', pubs, len(C.PUBS), 'papers in all')}

{opener(4, 'experience', 'Experience', 't-verm', exp, len(C.POSITIONS), 'positions')}

{opener(5, 'service', 'Funding and service', 't-blue', service, len(C.GRANTS), 'grants as PI')}

{opener(6, 'contact', 'Contact', 't-saff', contact, len(K.CONTACT), 'profiles')}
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
        f'<section class="year" data-year="{y}" id="y{y}" aria-labelledby="y{y}-h"><h2 id="y{y}-h">{y if y else "undated"}</h2>'
        f'<ol class="bib">{"".join(bib_item(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    cnt = K.counts(C)
    # the record by year, stacked by kind; each column is a link to its year
    per = {}
    for p in C.PUBS:
        per.setdefault(p['year'], []).append(p['kind'])
    y0, y1 = span[0], span[-1]
    top = max(len(v) for v in per.values())
    cols = []
    for y in range(y0, y1 + 1):
        ks = per.get(y, [])
        segs = ''.join(f'<span class="u {k}"></span>' for k in ('preprint', 'conference', 'journal') for _ in range(ks.count(k)))
        lab = f'{y}: {len(ks)} publication{"s" if len(ks) != 1 else ""}'
        inner = f'<span class="stack" style="--n:{len(ks)}">{segs}</span><span class="y">{str(y)[2:]}</span>'
        cols.append(f'<a class="col" href="#y{y}" aria-label="{lab}">{inner}</a>' if ks else
                    f'<span class="col empty" aria-hidden="true">{inner}</span>')
    chart = (f'<nav class="bars" aria-label="Publications by year" style="--top:{top}">{"".join(cols)}</nav>'
             '<p class="legend"><span class="key journal">journal</span><span class="key conference">conference</span>'
             '<span class="key preprint">preprint</span><span class="unit">one square, one publication</span></p>')
    body = f'''
<section class="pubs-open" aria-labelledby="pt">
<div class="wrap">
<div class="pt-text">
<p class="kicker"><span>Alexey Paznikov</span> <span>The record</span></p>
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first and numbered
from the newest. The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<ul class="tally"><li><b>{cnt['journal']}</b> journal</li><li><b>{cnt['conference']}</b> conference</li><li><b>{cnt['preprint']}</b> preprint</li><li><b>{cnt['en']}</b> in English</li></ul>
</div>
<div class="pt-chart">{chart}</div>
</div>
</section>
<div class="filters-bar"><div class="wrap">
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button>{'<button type="button" aria-pressed="false" data-v="preprint">Preprint</button>' if cnt['preprint'] else ''}</div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</div></div>
<div class="wrap record">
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
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

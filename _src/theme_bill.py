"""theme_bill.py: "Bill", the homepage as a Swiss poster (International Typographic Style).

Signal red, printed as a field with black and white, and a second ink, cobalt, for the covers: the red carries the
name, the role and the research statement; everything below sits on an asymmetric grid of white paper with black rules
and big red numerals for the sections. Each system and each course gets a cover printed from the same four inks,
generated here from the entry: its colour is its research area (red for memory safety and race detection, cobalt for
performance engineering, white for HPC and MPI, black for multithreading), the figure is drawn from what the entry does,
the large mark is its first year and the small line names what it is. The four area bars are buttons: pressing one
shows only that area's systems. The covers are plain SVG computed at build time (seeded with sha256, so a rebuild is
byte-identical) and coloured by CSS, so the dark theme gets its own printing.

Numbering systems, kept apart: sections 01-06 (red display numerals), works by year (on their covers), papers by a
small catalogue number 1-54 (oldest = 1) on the publications page.

Type: one grotesque in four static cuts (text 400 and 650, condensed 700 and 900), subset and renamed, in bill/fonts/.
"""
import hashlib
import math
import re
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'bill'

# ---------------------------------------------------------------- research areas: the live page's three area texts, and
# the capability / race-detection thread the lede names, described in phrases taken from the positions and the work list
AREAS = [
    ('safe', 'Memory safety and race detection', 'LLVM analyses that make ThreadSanitizer up to 1.9× faster; the LLVM '
     'toolchain for Capstone, a RISC-V capability extension; the interactive tutorial Memory Safety with Hardware Capabilities.'),
    ('perf', 'Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM '
     'and Clang transformations, profiling and instrumentation.'),
    ('mpi', 'HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, '
     'distributed data structures.'),
    ('mt', 'Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional '
     'and non-volatile memory, OpenMP.'),
]
AREA_NAME = {k: n for k, n, _ in AREAS}
INK = {'safe': 'red', 'perf': 'blue', 'mpi': 'paper', 'mt': 'ink'}   # how an area prints

# every system and course: (area, figure). Keyed by the exact title in C.WORK; render() fails on a missing entry.
ENTRY = {
    'Faster data-race detection': ('safe', 'threads'),
    'LLVM toolchain for Capstone': ('safe', 'caps'),
    'WTC: compiling concurrent queues': ('mt', 'queue'),
    'Data layout optimisation in LLVM': ('perf', 'fields'),
    'Collectives for MPI RMA': ('mpi', 'tree'),
    'Relaxed distributed data structures': ('mpi', 'lanes'),
    'Delegation-based locks': ('mt', 'star'),
    # the courses print in the ink of the area they teach (their cards name the course kind, not an area)
    'Compiling neural networks': ('perf', 'graph'),
    'GPU from the inside': ('mpi', 'warp'),
    'Memory Safety with Hardware Capabilities': ('safe', 'bounds'),
}
KIND = {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'}


def work_label(kind, url):
    """What a system is, honestly: a paper, public code, or (no public link) a research project."""
    if kind == 'research':
        return 'Paper'
    return 'Code' if url and 'github.com' in url else 'Project'


# ---------------------------------------------------------------- covers
def rng(text):
    """A deterministic stream in [0, 1) from the entry's title (sha256 counter mode; Python's hash() is salted)."""
    seed, n = hashlib.sha256(text.encode()).digest(), 0
    while True:
        h = hashlib.sha256(seed + n.to_bytes(4, 'big')).digest()
        n += 1
        for i in range(0, 32, 4):
            yield int.from_bytes(h[i:i + 4], 'big') / 2 ** 32


def f(x):
    return f'{x:.1f}'.rstrip('0').rstrip('.')


def fig_threads(r):
    """Four threads; their memory accesses as marks. Filled: still checked. Open: instrumentation removed."""
    s = []
    for k in range(4):
        x = 186 + k * 28
        s.append(f'<path class="ls" d="M{x} 44V192" stroke-width="3"/>')
        ys = sorted(50 + int(next(r) * 128) for _ in range(4))
        for j, y in enumerate(ys):
            kept = (k + j) % 4 == 0
            s.append(f'<rect class="{"fg" if kept else "ol"}" x="{x - 8}" y="{y}" width="16" height="16"/>')
    y = 90 + int(next(r) * 60)
    s.append(f'<rect class="ac" x="186" y="{y}" width="28" height="8"/>')
    return ''.join(s)


def fig_caps(r):
    """Memory in three rows of cells; capabilities as frames around runs of them; the cursor cell in the accent."""
    s, cw = [], 32
    for row, (a, b) in enumerate(((0, 5), (3, 7))):
        y = 66 + row * 62
        for c in range(8):
            s.append(f'<rect class="fg" x="{22 + c * cw + 4}" y="{y}" width="{cw - 8}" height="26"/>')
        s.append(f'<rect class="fr" x="{22 + a * cw}" y="{y - 10}" width="{(b - a) * cw}" height="46" stroke-width="4"/>')
        if row == 1:
            s.append(f'<rect class="ac" x="{22 + 5 * cw + 4}" y="{y}" width="{cw - 8}" height="26"/>')
    return ''.join(s)


def fig_queue(r):
    """Many producer threads into one queue, one consumer out: the shape the compiler proves and specialises."""
    s = ['<path class="ls" d="M24 70L118 118M24 118H118M24 166L118 118" stroke-width="3"/>']
    for k in range(5):
        x = 122 + k * 30
        s.append(f'<rect class="{"fg" if k < 3 else "ol"}" x="{x}" y="104" width="26" height="28"/>')
    s.append('<path class="as" d="M272 118H292" stroke-width="5"/>')
    s.append('<rect class="ac" x="122" y="148" width="146" height="8"/>')
    return ''.join(s)


def fig_fields(r):
    """A structure's fields as bars, before (left) and after reordering by heat (right); the hot field in the accent."""
    w = [30 + int(next(r) * 80) for _ in range(6)]
    hot = max(range(6), key=lambda i: w[i])
    s = []
    for i, x in enumerate(w):
        s.append(f'<rect class="{"ac" if i == hot else "fg"}" x="24" y="{52 + i * 21}" width="{x}" height="13"/>')
    for j, i in enumerate(sorted(range(6), key=lambda i: -w[i])):
        s.append(f'<rect class="{"ac" if i == hot else "fg"}" x="{276 - w[i]}" y="{52 + j * 21}" width="{w[i]}" height="13"/>')
    s.append('<path class="ls" d="M140 110H160M154 104L160 110L154 116" stroke-width="3"/>')
    return ''.join(s)


def fig_tree(r):
    """A binomial broadcast tree: the root, then 1, 2 and 4 new holders per round."""
    s = []
    pos = {0: (150, 54), 1: (78, 104), 2: (222, 104), 3: (42, 154), 4: (114, 154), 5: (186, 154), 6: (258, 154)}
    for a, b in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        s.append(f'<path class="ls" d="M{x1} {y1}L{x2} {y2}" stroke-width="3"/>')
    for k, (x, y) in pos.items():
        s.append(f'<circle class="{"ac" if k == 0 else "fg"}" cx="{x}" cy="{y}" r="{13 if k == 0 else 10}"/>')
    return ''.join(s)


def fig_lanes(r):
    """Several queues side by side, items anywhere along them: a relaxed structure trades order for scale."""
    s = []
    for k in range(4):
        y = 60 + k * 34
        s.append(f'<path class="ls" d="M24 {y + 9}H276" stroke-width="2"/>')
        xs = sorted({24 + int(next(r) * 9) * 28 for _ in range(3)})
        for x in xs:
            s.append(f'<rect class="fg" x="{x}" y="{y}" width="22" height="18"/>')
    s.append(f'<rect class="ac" x="{24 + 9 * 28 - 6}" y="52" width="10" height="136"/>')
    return ''.join(s)


def fig_star(r):
    """Clients delegate their critical sections to one server core."""
    cx, cy, s = 186, 112, []
    pts = []
    for k in range(7):
        a = math.radians(-190 + k * 34 + next(r) * 8)
        pts.append((cx + 84 * math.cos(a), cy + 84 * math.sin(a) * 0.82))
    for x, y in pts:
        s.append(f'<path class="ls" d="M{f(x)} {f(y)}L{cx} {cy}" stroke-width="3"/>')
    for x, y in pts:
        s.append(f'<rect class="fg" x="{f(x - 8)}" y="{f(y - 8)}" width="16" height="16"/>')
    s.append(f'<circle class="ac" cx="{cx}" cy="{cy}" r="26"/>')
    return ''.join(s)


def fig_warp(r):
    """One warp of 32 lanes at a branch: the first half runs, the second waits its turn."""
    s = []
    for i in range(32):
        x, y = 24 + (i % 8) * 32, 52 + (i // 8) * 32
        s.append(f'<rect class="{"fg" if i % 8 < 4 else "ol"}" x="{x}" y="{y}" width="24" height="24"/>')
    s.append('<rect class="ac" x="146" y="44" width="6" height="128"/>')
    return ''.join(s)


def fig_graph(r):
    """relu(x @ W + b): three inputs, three operations fused into one kernel (the frame)."""
    s = ['<path class="ls" d="M48 64H160M48 106C104 106 116 70 160 66M48 148C104 148 116 112 160 108M206 80V94M206 122V136M252 150H290" stroke-width="3"/>']
    for y in (64, 106, 148):
        s.append(f'<circle class="fg" cx="40" cy="{y}" r="11"/>')
    for y in (52, 94, 136):
        s.append(f'<rect class="fg" x="160" y="{y}" width="92" height="28" rx="14"/>')
    s.append('<rect class="fa" x="144" y="38" width="124" height="140" stroke-width="5"/>')
    return ''.join(s)


def fig_bounds(r):
    """A capability over a 16-byte buffer: the access one past the end is refused."""
    s = ['<path class="ls" d="M28 78V58H220V78" stroke-width="4"/>']
    for c in range(8):
        cls = 'fg' if c < 6 else ('ac' if c == 6 else 'ol')
        s.append(f'<rect class="{cls}" x="{26 + c * 32}" y="90" width="26" height="44"/>')
    s.append('<path class="as" d="M247 186V148M236 160L247 146L258 160" stroke-width="5"/>')
    return ''.join(s)


FIGS = {'threads': fig_threads, 'caps': fig_caps, 'queue': fig_queue, 'fields': fig_fields, 'tree': fig_tree,
        'lanes': fig_lanes, 'star': fig_star, 'warp': fig_warp, 'graph': fig_graph, 'bounds': fig_bounds}


NUM = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen '
                                  'fifteen sixteen seventeen eighteen nineteen twenty'.split())}


def course_size(blurb):
    """'in sixteen chapters' / 'Nine short C programs' in a course blurb -> (16, 'chapters')."""
    m = re.search(r'\b([A-Za-z]+) (?:short C )?(chapters|programs)\b', blurb)
    assert m and m.group(1).lower() in NUM, blurb[:60]
    return NUM[m.group(1).lower()], m.group(2)


def cover(title, label, mark, unit=''):
    """The poster: the figure and a small line naming what the entry is. A course carries its size as the large mark
    ("16 chapters"); a system carries its years as a date line, so its figure, not a year, leads the poster."""
    area, fig = ENTRY[title]
    body = FIGS[fig](rng(title))
    if unit:
        foot = f'<text class="cv-n" x="14" y="282">{mark}<tspan class="cv-u" dx="10">{unit}</tspan></text>'
    else:
        body = f'<g transform="translate(0 30)">{body}</g>'
        foot = f'<text class="cv-m" x="22" y="278">{mark}</text>'
    return (f'<svg class="cv cv-{INK[area]}" viewBox="0 0 300 300" aria-hidden="true" focusable="false">'
            f'<rect class="bg" width="300" height="300"/>{body}'
            f'<text class="cv-d" x="22" y="30">{label}</text>{foot}</svg>')


# ---------------------------------------------------------------- page parts
def number(C):
    """Number the papers from the oldest (1) to the newest (54), newest first in every list."""
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    for i, p in enumerate(order):
        p['n'] = len(order) - i
    return order


def go_label(url):
    if url.endswith('.pdf'):
        return 'PDF'
    return 'DOI' if 'doi.org' in url else 'Link'


def pub_li(C, p, meta=True):
    esc = C.esc
    tags = f'<span class="pk">{KIND[p["kind"]]}{" · in Russian" if p["ru"] else ""}</span>' if meta else ''
    left = (f'<span class="pn" aria-label="Number {p["n"]}">{p["n"]}</span>' if meta else
            f'<span class="py">{p["year"]}</span>')
    go = (f'<a class="go" href="{esc(p["url"])}" aria-label="{go_label(p["url"])}: {esc(p["title"] or "")}">{go_label(p["url"])}'
          f'<span aria-hidden="true">&nbsp;→</span></a>' if p['url'] else '<span class="go-0" aria-hidden="true"></span>')
    return (f'<li id="p{p["n"]}" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}">'
            f'{left}<div class="pb"><span class="t">{C.pub_html(p)}</span>{tags}</div>{go}</li>')


def head(num, title, hid, aside=''):
    return (f'<header class="sh"><span class="sn" aria-hidden="true">{num}</span><h2 id="{hid}">{title}</h2>'
            + (f'<p class="sa">{aside}</p>' if aside else '') + '</header>')


THEME_CTL = ('<div class="mode" role="group" aria-label="Colour theme">'
             '<button type="button" data-mode="auto" aria-pressed="true">Auto</button>'
             '<button type="button" data-mode="light" aria-pressed="false">Light</button>'
             '<button type="button" data-mode="dark" aria-pressed="false">Dark</button></div>')


def shell(C, ctx, title, desc, current, body, page):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Teaching', 'index.html#teaching'), ('Research', 'index.html#research'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
{K.HEAD_JS}
<link rel="preload" href="fonts/cond-900.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/text-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body class="pg-{page}">
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html"><span class="sq" aria-hidden="true"></span>Alexey Paznikov</a>
<nav aria-label="Site">{nav}</nav>
{THEME_CTL}
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="g">
<p class="f-n">Alexey Paznikov</p>
<p>Senior Research Fellow, National University of Singapore. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
<script src="bill.js"></script>
{C.MAIL_JS}
</body>
</html>
'''


def home(C, ctx):
    esc = C.esc
    order = number(C)
    work = [w for w in C.WORK if w[0] != 'tutorial']
    for w in C.WORK:
        assert w[2] in ENTRY, w[2]
    links = [(t, h) for t, h in C.LINKS if h not in ('publications.html',)]
    contact = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in links)
    now = ''.join(f'<li><span class="nd">{d}</span><span class="nt">{h}</span></li>' for d, h in K.now_items(C))
    na = {k: sum(ENTRY[w[2]][0] == k for w in work) for k, _, _ in AREAS}
    areas = ''.join(f'<div class="ar ar-{INK[k]}" data-a="{k}"><h3><button type="button" class="ak" aria-pressed="false" data-a="{k}" '
                    f'aria-controls="works"><span class="sw" aria-hidden="true"></span><span class="an">{esc(n)}</span>'
                    f'<span class="ac-n">{na[k]} {"system" if na[k] == 1 else "systems"}</span></button></h3><p>{esc(d)}</p></div>'
                    for k, n, d in AREAS)

    def card(label, title, years, desc, url, lab, blurb_cls='wd', kicker=None, mark=None):
        """A poster and its programme note. The title is the link; it covers the whole card (a stretched link), so the
        card opens on a tap anywhere while its accessible name stays the title."""
        area = ENTRY[title][0]
        cv = cover(title, label, *(mark or (years,)))
        meta = (f'<p class="wa">{esc(kicker)}</p>' if kicker else
                f'<p class="wa"><span class="sw sw-{INK[area]}" aria-hidden="true"></span>{esc(AREA_NAME[area])}</p>')
        head_ = f'<a class="wk" href="{esc(url)}">{esc(title)}</a>' if url else f'<span class="wk-0">{esc(title)}</span>'
        go = (f'<p class="wg" aria-hidden="true">{esc(lab)}&nbsp;→</p>' if url else '<p class="wg wg-0">No public code</p>')
        return (f'<li class="w{" w-l" if url else ""}" data-a="{area}"><div class="wl">{cv}<div class="wx"><h3 class="wt">{head_}</h3>'
                f'{"" if kicker else f"<p class=wy>{esc(years)}</p>"}{meta}<p class="{blurb_cls}">{esc(desc)}</p>{go}</div></div></li>')

    cards = ''.join(card(work_label(k, u), t, y, d, u, lab) for k, y, t, d, u, lab in work)
    courses = ''.join(card(k.split(' · ')[0].replace('Interactive ', '').capitalize(), t, k.split(' · ')[1], b, u, go, 'wd wd-c',
                           kicker=k, mark=course_size(b)) for k, t, b, u, go, _key in K.courses(C))
    recent = ''.join(pub_li(C, p, meta=False) for p in order[:5])
    pos = ''.join(f'<li><span class="xy">{esc(y)}</span><div class="xr"><h3>{esc(r)}</h3><p class="xo">{esc(o)}</p></div>'
                  f'<p class="xd">{esc(d)}</p></li>' for y, r, o, d in C.POSITIONS)
    lists = [('Research grants, as principal investigator', C.GRANTS, 'grants'),
             ('Program committees and editorial boards', C.COMMITTEES, 'pc'), ('Honours and awards', C.HONORS, 'hon')]
    svc = ''.join(f'<details class="sv" open><summary><span class="svn">{len(L)}</span><span class="svt">{esc(t)}</span></summary>'
                  f'<ul class="plain">{"".join(f"<li>{esc(x)}</li>" for x in L)}</ul></details>' for t, L, _ in lists)
    kc = K.counts(C)
    y0 = min(p['year'] for p in C.PUBS)
    body = f'''
<section class="hero" aria-labelledby="name">
<div class="g hero-g">
<p class="role"><span>Senior Research Fellow</span> <span>National University of Singapore</span></p>
<h1 id="name"><span>Alexey</span> <span>Paznikov</span></h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<figure class="ph"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<nav class="reach" aria-label="Contact and profiles"><ul>{contact}</ul></nav>
</div>
</section>

<section class="now" aria-labelledby="now-h">
<div class="g"><h2 id="now-h" class="now-h">Now</h2><ul class="now-l">{now}</ul></div>
</section>

<section class="sect" id="teaching" aria-labelledby="teaching-h">
<div class="g">
{head('01', 'Teaching', 'teaching-h', 'Three interactive courses, 2026')}
<div class="sc">
<ol class="works courses">{courses}</ol>
<div class="taught">
<p><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) ·
Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p><b>Supervision.</b> {K.SUPERVISION}</p>
</div>
</div>
</div>
</section>

<section class="sect" id="research" aria-labelledby="research-h">
<div class="g">
{head('02', 'Research', 'research-h', f'Systems built, {min(int(w[1][:4]) for w in work)}–2026. Press an area to show only its systems.')}
<div class="sc">
<div class="areas" role="group" aria-label="Show the systems of one area">{areas}</div>
<p class="sr-only" id="pick" aria-live="polite"></p>
<ol class="works" id="works">{cards}</ol>
</div>
</div>
</section>

<section class="sect" id="publications" aria-labelledby="pubs-h">
<div class="g">
{head('03', 'Publications', 'pubs-h', f'{kc["all"]} papers since {y0}: {kc["journal"]} journal, {kc["conference"]} conference, {kc["preprint"]} preprint')}
<div class="sc">
<ol class="plist recent">{recent}</ol>
<p class="more"><a href="publications.html">All {kc["all"]} publications, with search and filters&nbsp;<span aria-hidden="true">→</span></a></p>
</div>
</div>
</section>

<section class="sect" id="experience" aria-labelledby="exp-h">
<div class="g">
{head('04', 'Experience', 'exp-h')}
<div class="sc">
<ol class="xp">{pos}</ol>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</div>
</div>
</section>

<section class="sect" id="service" aria-labelledby="svc-h">
<div class="g">
{head('05', 'Funding and service', 'svc-h')}
<div class="sc svc">{svc}</div>
</div>
</section>

<section class="sect contact" id="contact" aria-labelledby="ct-h">
<div class="g">
{head('06', 'Contact', 'ct-h')}
<div class="sc">
<p class="mail"><a href="index.html#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="cvl"><a href="{K.CV}">CV (PDF)</a></p>
<ul class="clinks">{''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in K.CONTACT)}</ul>
</div>
</div>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body, 'home')


def publications(C, ctx):
    order = number(C)
    years = []
    for p in order:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    groups = ''.join(f'<section class="yr" data-year="{y}" aria-labelledby="y{y}"><h2 class="yh" id="y{y}">{y}</h2>'
                     f'<ol class="plist">{"".join(pub_li(C, p) for p in items)}</ol></section>' for y, items in years)
    kc = K.counts(C)
    y0, y1 = min(p['year'] for p in C.PUBS), max(p['year'] for p in C.PUBS)
    stats = ''.join(f'<li><span class="stn">{n}</span><span class="stl">{lab}</span></li>' for n, lab in
                    ((kc['all'], 'papers'), (kc['journal'], 'journal'), (kc['conference'], 'conference'), (y0, 'first paper')))
    seg = ''.join(f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-v="{v}">{t}</button>'
                  for v, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="hero hero-p" aria-labelledby="pt">
<div class="g hero-g">
<p class="role"><span><a href="index.html">Alexey Paznikov</a></span> <span>National University of Singapore</span></p>
<h1 id="pt">Publications</h1>
<ul class="stats">{stats}</ul>
<p class="lede">Newest first; numbered from 1 (the oldest) to {kc['all']} (the newest). The 2020 online-first entry of the
Journal of Supercomputing paper is folded into its 2021 volume.</p>
</div>
</section>
<div class="fbar"><div class="g">
<div class="filters" role="search" aria-label="Filter publications">
<label for="q" class="sr-only">Search titles, venues and co-authors</label>
<input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off">
<div class="seg" id="kind" role="group" aria-label="Kind">{seg}</div>
<label class="ck"><input type="checkbox" id="en"> <span>English only</span></label>
<p id="count" class="count" aria-live="polite">{kc['all']} of {kc['all']}</p>
</div></div></div>
<div class="g plist-g">
<p class="empty" id="empty" hidden>No paper matches. <button type="button" id="clear">Clear the filters</button></p>
{groups}
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, 'pubs')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for fn in (ASSETS / 'fonts').iterdir():
        shutil.copy2(fn, out / 'fonts' / fn.name)
    for n in ('home.css', 'bill.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

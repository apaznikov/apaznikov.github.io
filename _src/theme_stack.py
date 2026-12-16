"""theme_stack.py: "Stack", the homepage organised around one picture a systems researcher can stand behind: the layers
of a computer system, from the model down to the metal, and where each piece of work sits in them.

The first screen pairs the person (portrait, name, role, the live page's lede, every way to reach him, the "Now" list)
with the stack itself: five slabs of saturated colour, each a plain word (Neural networks, Parallel programs, Runtimes
and data structures, Compilers, Hardware). Beside it, the ten entries of C.WORK as a numbered index; each entry carries
its own five-bar signature, the layers it touches. Choosing an entry (tap, click, hover or focus) lights its layers in
the stack and fills the reading plate under it; choosing a slab marks the entries that touch it. Without script every
entry shows its text inline. The rest of the page is quiet: the same five colours return only as each course's field
and as the strip under the masthead.

LAYERS and LAYERS_OF below are the only judgement this theme adds to the content; render() asserts that every entry of
C.WORK is placed. Type: Sofia Sans Extra Condensed (display), Sofia Sans (labels), Literata (text), all OFL, self-hosted
and subset by _src/stack/make_fonts.py."""
import hashlib
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'stack'
FILES = ('home.css', 'stack.js', 'pubs.js')

# The layers, top (furthest from the machine) to bottom. (key, name, what it covers)
LAYERS = [
    ('nn', 'Neural networks', 'Models and the code they become'),
    ('par', 'Parallel programs', 'MPI, OpenMP, threads'),
    ('rt', 'Runtimes and data structures', 'Locks, queues, collectives, sanitizers'),
    ('cc', 'Compilers', 'LLVM, Clang, MLIR, Triton'),
    ('hw', 'Hardware', 'Multicore memory, GPUs, capability RISC-V'),
]
# C.WORK entry title -> the layers it changes
LAYERS_OF = {
    'Faster data-race detection': ('par', 'rt', 'cc'),
    'LLVM toolchain for Capstone': ('cc', 'hw'),
    'WTC: compiling concurrent queues': ('par', 'rt', 'cc'),
    'Compiling neural networks': ('nn', 'cc', 'hw'),
    'GPU from the inside': ('par', 'cc', 'hw'),
    'Memory Safety with Hardware Capabilities': ('rt', 'cc', 'hw'),
    'Data layout optimisation in LLVM': ('cc', 'hw'),
    'Collectives for MPI RMA': ('par', 'rt'),
    'Relaxed distributed data structures': ('par', 'rt'),
    'Delegation-based locks': ('rt', 'hw'),
}
LNAME = {k: n for k, n, _ in LAYERS}
KIND = {'research': 'Research', 'code': 'Software', 'tutorial': 'Course'}
# the course card's field takes the colour of the layer the course is mostly about
COURSE_LAYER = {'nn': 'nn', 'gpu': 'par', 'mem': 'hw'}

# Text the live page carries outside content.py and homekit.py, copied verbatim from theme_blueprint.py
ROLE = ('Senior Research Fellow', 'National University of Singapore')
LEDE_HEAD = ('I work on making parallel programs fast and correct on the machines they actually run on: performance '
             'engineering, compilers, MPI and multithreading.')
AREAS = [('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.'),
         ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.'),
         ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.')]
TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · '
          'Parallel Computing Technologies · Object-oriented Programming (C++)')

ARROW = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M2 8h11M9 3.5 13.5 8 9 12.5"/></svg>')
ARROW_NE = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M4 12 12 4M5.5 4H12v6.5"/></svg>')


# ---- the course figures (Blueprint's three, viewBoxes trimmed to 400 units and labels set at 18 units, so the
# labels stay at 11 px or more where the field is narrowest); each is drawn in its field's own ink

def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="2" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="16 3 400 170" class="capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 62V48H{x(16)}V62" class="br"/><text x="{x(0)}" y="38" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="3" class="ref"/>'
            f'<path d="M{x(16) + 10} 134V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 62}" y="134" class="code">p[16]</text></svg>')


def warp_diagram():
    x = lambda k: 26 + k * 12
    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="1.5" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="16 -9 400 170" class="warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="50" class="lab">pass 1 · a()</text>{row(58, lambda k: k < 16, "on")}'
            f'<text x="26" y="108" class="lab">pass 2 · b()</text>{row(116, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 36V142" class="cut"/></svg>')


def fusion_diagram():
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 19}" class="{cls}t" text-anchor="middle">{lab}</text>')
    return ('<svg viewBox="30 0 400 170" class="nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="20" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 57H196M84 99C140 99 150 63 196 61M84 141C140 141 150 105 196 103M248 70V86M248 112V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="134" rx="10" class="k"/>'
            '<text x="324" y="104" class="lab">one kernel</text></svg>')


DIAGRAMS = {'mem': capability_diagram, 'gpu': warp_diagram, 'nn': fusion_diagram}


def ver(name):
    # a content hash in the URL: Pages caches assets for 10 minutes, so a changed file gets a new URL
    return f'{name}?v={hashlib.sha256((ASSETS / name).read_bytes()).hexdigest()[:10]}'


def mark(layers, cls='sig'):
    """The entry's five-bar signature: one bar per layer, filled where the entry touches it."""
    bars = ''.join(f'<i class="b l-{k}{" on" if k in layers else ""}"></i>' for k, _, _ in LAYERS)
    return f'<span class="{cls}" aria-hidden="true">{bars}</span>'


def layer_words(C, layers):
    return ''.join(f'<span class="lw l-{k}">{C.esc(LNAME[k])}</span>' for k, _, _ in LAYERS if k in layers)


NAV = (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'), ('Publications', 'publications.html'),
       ('CV', K.CV), ('Contact', 'index.html#contact'))

MODE = ('<div class="mode" id="mode" role="group" aria-label="Colour theme">'
        '<button type="button" data-v="auto" aria-pressed="true">Auto</button>'
        '<button type="button" data-v="light" aria-pressed="false">Light</button>'
        '<button type="button" data-v="dark" aria-pressed="false">Dark</button></div>')


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for t, h in NAV)
    strip = ''.join(f'<i class="l-{k}"></i>' for k, _, _ in LAYERS)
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
<link rel="preload" href="fonts/sofia-xcond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/literata.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver('home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="mast"><div class="wrap bar">
<a class="brand" href="index.html"{' aria-current="page"' if current == 'index.html' else ''}>Alexey Paznikov</a>
<nav class="site" aria-label="Site">{nav}</nav>
{MODE}
</div><div class="strip" aria-hidden="true">{strip}</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>Last updated December 2026. Set in Sofia Sans and Literata.</p>
<p><a class="gh" href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
<script src="{ver('stack.js')}"></script>
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def url_label(s):
    """A link label like github.com/a/b-c: a break allowed after every slash."""
    return '/<wbr>'.join(s.split('/'))


def home(C, ctx):
    esc = C.esc
    missing = [w[2] for w in C.WORK if w[2] not in LAYERS_OF]
    assert not missing, f'place these C.WORK entries in LAYERS_OF: {missing}'

    links = [(f'<a href="index.html#contact" data-mail="{C.MAIL}">Email</a>')] + \
            [C.link(t, h) for t, h in C.LINKS if h not in ('MAIL', 'publications.html')]
    # the short Now list, with the paper given by its title (K's full item) rather than as "Race-detection paper"
    full = dict(K.now_items(C))
    now = ''.join(f'<li><span class="when">{d}</span><p>{full[d] if d == "Nov 2026" else h}</p></li>'
                  for d, h in K.now_items(C, short=True))

    count = {k: sum(k in LAYERS_OF[w[2]] for w in C.WORK) for k, _, _ in LAYERS}
    slabs = ''.join(
        f'<li><button type="button" class="slab l-{k}" data-l="{k}" aria-pressed="false">'
        f'<span class="sn">{esc(n)}</span><span class="sd">{esc(d)}</span>'
        f'<span class="sc">{count[k]}<span class="sr-only"> {"entry" if count[k] == 1 else "entries"}</span></span></button></li>'
        for k, n, d in LAYERS)

    rows = []
    for i, (kind, y, t, d, u, lab) in enumerate(C.WORK):
        ls = LAYERS_OF[t]
        go = (f'<a class="go" href="{u}">{url_label(esc(lab))}{ARROW_NE}</a>' if u else '')
        rows.append(
            f'<li data-l="{" ".join(ls)}" id="e{i + 1:02d}"><button type="button" class="w" aria-expanded="true" aria-controls="w{i}">'
            f'<span class="no">{i + 1:02d}</span>{mark(ls)}<span class="wt">{esc(t)}</span><span class="wy">{esc(y)}</span></button>'
            f'<div class="more" id="w{i}"><p class="meta"><span class="kind">{KIND.get(kind, kind)}</span> {layer_words(C, ls)}</p>'
            f'<p class="wd">{esc(d)}</p>{go}</div></li>')
    index = ''.join(rows)

    areas = ''.join(f'<div><h3>{t}</h3><p>{d}</p></div>' for t, d in AREAS)

    courses = []
    for kick, t, b, u, go, key in K.courses(C):
        w = next(w for w in C.WORK if w[2] == t)
        lk = COURSE_LAYER[key]
        courses.append(f'''<article class="course" aria-labelledby="c-{key}">
<a class="field l-{lk}" href="{u}" tabindex="-1" aria-hidden="true">{DIAGRAMS[key]()}</a>
<div class="cbody"><p class="kicker">{mark(LAYERS_OF[w[2]], 'sig small')} {esc(kick)}</p>
<h3 id="c-{key}"><a href="{u}">{esc(t)}</a></h3>
<p class="stand">{esc(w[3])}</p>
<p>{esc(b)}</p>
<p class="cta"><a href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}{ARROW}</a></p></div>
</article>''')
    courses = ''.join(courses)

    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(f'<li><span class="py">{p["year"]}</span><p>{C.pub_html(p)}</p></li>' for p in recent)
    pos = ''.join(f'<li><span class="py">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    contact = ''.join(f'<li><a href="{h}">{t}{ARROW_NE}</a></li>' for t, h in K.CONTACT)

    body = f'''
<section class="hero" aria-labelledby="name">
<div class="wrap">
<div class="who">
<div class="id">
<p class="role"><span>{ROLE[0]}</span> <span>{ROLE[1]}</span></p>
<div class="idr">
<figure class="ph"><img src="photo-480.webp" width="480" height="640" alt="Alexey Paznikov"></figure>
<h1 id="name"><span>Alexey</span> <span class="sur">Paznikov</span></h1>
</div>
</div>
<div class="who2">
<p class="lede">{LEDE_HEAD} {K.LEDE_TAIL}</p>
<nav class="reach" aria-label="Contact and profiles">{''.join(links)}</nav>
</div>
<aside class="now" aria-labelledby="now-h">
<h2 id="now-h">Now</h2>
<ol>{now}</ol>
</aside>
</div>
<div class="work" id="research">
<div class="wl">
<h2 id="work-h" class="ph2">Selected work</h2>
<ol class="index" aria-labelledby="work-h">{index}</ol>
</div>
<div class="plate" aria-labelledby="stack-h">
<h2 id="stack-h" class="ph2">Where it sits</h2>
<p class="hint">The layers of a computer system, from the model down to the hardware. An entry lights the layers it changes; a layer lists what touches it.</p>
<ol class="slabs" aria-label="Layers, from the model to the hardware">{slabs}</ol>
<div class="cap" id="cap" aria-live="polite"></div>
</div>
</div>
<div class="areas">{areas}</div>
</div>
</section>

<section class="pubs" id="publications" aria-labelledby="pubs-h">
<div class="wrap">
<header class="sh"><h2 id="pubs-h"><span class="n">01</span>Recent publications</h2></header>
<ol class="recent">{sel}</ol>
<p class="more-link"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>
</div>
</section>

<section class="teaching" id="teaching" aria-labelledby="teaching-h">
<div class="wrap">
<header class="sh"><h2 id="teaching-h"><span class="n">02</span>Teaching</h2></header>
<div class="courses">{courses}</div>
<div class="runins">
<p><b>Courses taught.</b> {TAUGHT}.</p>
<p><b>Supervision.</b> {K.SUPERVISION}</p>
</div>
</div>
</section>

<section class="exp" id="experience" aria-labelledby="exp-h">
<div class="wrap">
<header class="sh"><h2 id="exp-h"><span class="n">03</span>Experience</h2></header>
<ol class="cv">{pos}</ol>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</div>
</section>

<section class="svc" id="service" aria-labelledby="svc-h">
<div class="wrap">
<header class="sh"><h2 id="svc-h"><span class="n">04</span>Funding and service</h2></header>
<details open><summary><span class="ct">{len(C.GRANTS)}</span> Research grants, as principal investigator</summary><ul>{grants}</ul></details>
<details><summary><span class="ct">{len(C.COMMITTEES)}</span> Program committees and editorial boards</summary><ul>{comm}</ul></details>
<details><summary><span class="ct">{len(C.HONORS)}</span> Honours and awards</summary><ul>{hon}</ul></details>
</div>
</section>

<section class="contact" id="contact" aria-labelledby="ct-h">
<div class="wrap">
<header class="sh"><h2 id="ct-h"><span class="n">05</span>Contact</h2></header>
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<ul class="profiles">{contact}<li><a href="{K.CV}">CV (PDF){ARROW_NE}</a></li></ul>
</div>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body)


def publications(C, ctx):
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    n = len(order)
    years = []
    for i, p in enumerate(order):
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n - i, p))
    cnt = K.counts(C)
    label = {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'}

    def item(k, p):
        tags = f'<span class="kd {p["kind"]}">{label[p["kind"]]}</span>' + ('<span class="kd ru">In Russian</span>' if p['ru'] else '')
        return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">{k}</span>'
                f'<div><p>{C.pub_html(p)}</p><p class="tags">{tags}</p></div></li>')
    groups = ''.join(
        f'<section class="year" data-year="{y}" id="y{y}" aria-labelledby="y{y}-h"><h2 id="y{y}-h">{y if y else "undated"}</h2>'
        f'<ol>{"".join(item(k, p) for k, p in items)}</ol></section>' for y, items in years)
    jump = ''.join(f'<a href="#y{y}">{y}</a>' for y, _ in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    body = f'''
<section class="ptop" aria-labelledby="pt">
<div class="wrap">
<p class="role"><span>Alexey Paznikov</span></p>
<h1 id="pt">Publications</h1>
<p class="lede">{n} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first; numbered from 1 (the oldest)
to {n} (the newest). The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<ul class="tally"><li><b>{cnt['journal']}</b> journal</li><li><b>{cnt['conference']}</b> conference</li><li><b>{cnt['preprint']}</b> preprint</li><li><b>{cnt['en']}</b> in English</li></ul>
</div>
</section>
<div class="fbar"><div class="wrap">
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button>{'<button type="button" aria-pressed="false" data-v="preprint">Preprint</button>' if cnt['preprint'] else ''}</div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</div></div>
<div class="wrap record">
<nav class="jump" aria-label="Jump to a year">{jump}</nav>
<p id="none" class="none" hidden>No publications match these filters.</p>
{groups}
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {n} publications, with filters.', 'publications.html',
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

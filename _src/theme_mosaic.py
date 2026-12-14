"""theme_mosaic.py: "Mosaic", a programmatic poster after Karl Gerstner's Designing Programmes, in colour.

The first screen is generated from the publication record: every paper in C.PUBS is one cell on a grid with one
column per year. Within a year the cells stack bottom-up by research area, so the areas form strata across the
career. Colour is the area (an explicit per-paper table below, checked to cover every paper), form is the kind
(square journal, disc conference, half disc preprint), and a punched centre marks a paper in Russian. The name and
the reading panel are set into the cells the record leaves empty, computed from the counts, never placed by hand.
Hover or focus a cell to read the paper; click opens its DOI or PDF, or its entry on the publications page.

Every page is laid on the poster's module: the 20 year columns and the 4 section quarters both divide 60 units."""
import re
import shutil
import homekit as K
from pathlib import Path
from theme_blueprint import capability_diagram, warp_diagram, fusion_diagram

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'mosaic'

# Research areas, bottom stratum first (roughly the order the career moved through them). Each area has a short
# legend of its own, written to describe the papers filed under it (not the live site's broader area texts).
AREAS = [
    ('dist', 'Distributed systems', 'Scheduling and resource management in grids and multiclusters, reliability models, '
     'decentralised broadcast, cloud services and federated learning.'),
    ('mpi', 'HPC and MPI', 'Mapping MPI programs, collective operations, barriers, one-sided communication (MPI RMA) '
     'and PGAS languages.'),
    ('mt', 'Multithreading', 'Locks, concurrent pools, queues and hash tables, atomic operations, transactional memory '
     'and OpenMP on multicore machines.'),
    ('perf', 'Performance engineering', 'Making programs and computations faster: compiler instrumentation for race '
     'detection, and computations optimised with pre-trained models and graph traversal.'),
]
AREA = {k: (n, d) for k, n, d in AREAS}
ORDER = {k: i for i, (k, _, _) in enumerate(AREAS)}

# One row per paper: a fragment of its title (unique across the record) and its area. render() asserts that every
# paper matches exactly one row, so a new paper in content.py fails the build until it is filed here.
TOPIC_OF = [
    ('MPI Processes Mapping into Computer Cluster', 'mpi'),
    ('Decentralized Parallel Programs Scheduling', 'dist'),
    ('Parallel Task Streams', 'dist'),
    ('Parallel Multiprogramming in Distributed', 'dist'),
    ('Decentralized Scheduling of MPI Programs', 'dist'),
    ('Decentralized Resource Management Algorithms', 'dist'),
    ('Decentralized Scheduling Algorithms of Geographically', 'dist'),
    ('Scheduling Jobs in Grid Systems', 'dist'),
    ('Block Reduction Algorithm for Cray Chapel', 'mpi'),
    ('Mapping MPI-programs onto Multicluster', 'mpi'),
    ('decentralized grid scheduling with job migration', 'dist'),
    ('Communication Optimization in Parallel PGAS', 'mpi'),
    ('Fault-tolerant Resources Management', 'dist'),
    ('Efficiency Analysis Tools for Cray Chapel', 'mpi'),
    ('Mapping Parallel MPI-programs to Computational Clusters', 'mpi'),
    ('Optimizing Array Operations in Parallel PGAS', 'mpi'),
    ('Remote Core Locking synchronization // XI Int', 'mt'),
    ('thread-safe pool based on diffracting trees', 'mt'),
    ('Optimization method of remote core locking', 'mt'),
    ('Simulation of the algorithms for optimization of remote core locking', 'mt'),
    ('collective operations for distributed arrays', 'mpi'),
    ('Optimization of Thread Affinity and Memory Affinity', 'mt'),
    ('effectiveness of functioning of scalable distributed', 'dist'),
    ('Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer Systems // Proc.', 'mt'),
    ('Processor and Memory Affinity for Remote Core Locking', 'mt'),
    ('Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer Systems // Information Technology', 'mt'),
    ('Thread-safe Associative Arrays', 'mt'),
    ('Adaptive Algorithm of Barrier Synchronization in the MPI', 'mpi'),
    ('Distributed Relaxed Concurrent Queues in Remote Memory Access', 'mpi'),
    ('Access Localization to Objects of Scalable Concurrent Pools', 'mt'),
    ('Reliability Indices of Scalable Distributed', 'dist'),
    ('Adaptive Barrier Algorithm in MPI', 'mpi'),
    ('Evaluating the performance of atomic operations', 'mt'),
    ('relaxed concurrent data structures for contention minimization', 'mt'),
    ('Concurrent Hash Tables and Search Trees', 'mt'),
    ('Relaxed Concurrent Priority Queues', 'mt'),
    ('Cache Coherence Mechanism Performance', 'mt'),
    ('Parallel Threads Synchronization in Hybrid MPI', 'mt'),
    ('Distributed relaxed queue in Remote Memory Access', 'mpi'),
    ('efficiency of atomic operations in multi-core', 'mt'),
    ('Mathematical Computations Based on a Pre-trained AI', 'perf'),
    ('Leaderless Decentralized Atomic Broadcast', 'dist'),
    ('Kupriyanov M. S. Scalable Concurrent Pools', 'mt'),
    ('Big Numbers Computation', 'perf'),
    ('self-organized maps algorithm', 'dist'),
    ('regular computations based on neural networks', 'perf'),
    ('Adaptive MPI collective operations', 'mpi'),
    ('Accelerating Neural Network Training', 'mt'),
    ('Multipurpose Cloud-Based Compiler', 'dist'),
    ('Binomial Tree Broadcast', 'mpi'),
    ('MPI task mapping for multi-cluster', 'mpi'),
    ('lock-free distributed queue in MPI', 'mpi'),
    ('Towards Efficient Collectives for MPI Remote Memory Access', 'mpi'),
    ('Instrumentation Optimization for Practical Dynamic Race Detection', 'perf'),
]
# Selected work, filed the same way (keyed by its exact title)
WORK_AREA = {'Faster data-race detection': 'perf', 'LLVM toolchain for Capstone': 'perf',
             'WTC: compiling concurrent queues': 'perf', 'Data layout optimisation in LLVM': 'perf',
             'Collectives for MPI RMA': 'mpi', 'Relaxed distributed data structures': 'mpi',
             'Delegation-based locks': 'mt'}
KIND = {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'}
KORD = {'journal': 0, 'conference': 1, 'preprint': 2}
NAME_ROWS = 5          # rows the name block needs above the record
PANEL_COLS = 6         # columns the reading panel needs


def hay(p):
    return (p['text'] + ' | ' + (p['title'] or '')).lower()


def classify(C):
    """Attach area, display title, venue and the shared reverse number to every paper; fail on any gap."""
    for p in C.PUBS:
        hits = [a for frag, a in TOPIC_OF if frag.lower() in hay(p)]
        assert len(hits) == 1, (len(hits), p['text'][:90])
        p['area'] = hits[0]
        s = K.split(p['text'])
        if not p['title']:
            assert s, p['text'][:90]
        p['dtitle'] = (p['title'] or s[1]).strip().rstrip('.')
        p['venue'] = re.sub(r'\s*DOI:.*$', '', K.venue_clean(s[2])[1].strip()) if s else ''
        p['authors'] = re.sub(r'[,.]?\s*\d{4}\.?$', '', s[0].strip()).rstrip(',.') + '.' if s else ''
    assert all(sum(f.lower() in hay(p) for p in C.PUBS) == 1 for f, _ in TOPIC_OF), 'a fragment is ambiguous'
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    for i, p in enumerate(order):
        p['n'] = len(order) - i
    assert all(p['year'] for p in C.PUBS)


def href(p, page):
    """The paper itself when it has a link, else its entry on the publications page."""
    if p['url']:
        return C_esc(p['url'])
    return f'#p{p["n"]}' if page == 'pubs' else f'publications.html#p{p["n"]}'


def C_esc(s):
    import html
    return html.escape(s, quote=True)


def glyph(p, extra=''):
    ru = ' ru' if p['ru'] else ''
    return f'<span class="g a-{p["area"]} k-{p["kind"]}{ru}{extra}" aria-hidden="true"></span>'


def go_label(p):
    if not p['url']:
        return 'See the full entry'
    return 'Open the PDF' if p['url'].endswith('.pdf') else 'Open the paper (DOI)'


def poster(C, page, ident):
    """The record as a grid: one column per year, stacked bottom-up by area then kind. The name block and the reading
    panel take the empty top-left and top-right regions; their size comes from the counts."""
    esc = C.esc
    y0, y1 = min(p['year'] for p in C.PUBS), max(p['year'] for p in C.PUBS)
    cols = y1 - y0 + 1
    by = {y: sorted([p for p in C.PUBS if p['year'] == y], key=lambda p: (ORDER[p['area']], KORD[p['kind']], p['dtitle']))
          for y in range(y0, y1 + 1)}
    rows = max(8, max(len(v) for v in by.values()))
    lead = next((c for c in range(cols) if len(by[y0 + c]) > rows - NAME_ROWS), cols)
    trail = next((c for c in range(cols) if len(by[y1 - c]) > rows - NAME_ROWS), cols)
    name_cols, panel_cols = min(lead, cols // 2), min(trail, PANEL_COLS)
    # the name needs at least 8 empty columns on the left and the panel 4 on the right; if a future record fills
    # them, fail the build rather than set text over cells
    assert name_cols >= 8 and panel_cols >= 4, ('the record leaves no room for the name or the panel', name_cols, panel_cols)
    name_rows = rows - max(len(by[y0 + c]) for c in range(name_cols))
    panel_rows = rows - max(len(by[y1 - c]) for c in range(panel_cols))
    cells, axis = [], []
    for c in range(cols):
        y = y0 + c
        cls = ' nil' if not by[y] else ''
        cls += ' q' if y % 5 == 0 else ''
        axis.append(f'<span class="yr{cls}" style="--c:{c + 1};--mr:{cols - c + 1}" data-c="{c + 1}">{y}</span>')
        for i, p in enumerate(by[y]):
            name = (f'{p["dtitle"]}. {y}, {KIND[p["kind"]].lower()}, {AREA[p["area"]][0]}'
                    + (', in Russian' if p['ru'] else ''))
            cells.append(
                f'<a class="cell a-{p["area"]} k-{p["kind"]}{" ru" if p["ru"] else ""}" href="{href(p, page)}" '
                f'style="--c:{c + 1};--r:{rows - i};--mr:{cols - c + 1};--mc:{i + 2}" data-c="{c + 1}" data-i="{i}" data-n="{p["n"]}" '
                f'data-y="{y}" data-k="{KIND[p["kind"]]}" data-a="{esc(AREA[p["area"]][0])}" data-ru="{int(p["ru"])}" '
                f'data-ti="{esc(p["dtitle"])}" data-au="{esc(p["authors"])}" data-v="{esc(p["venue"])}" data-go="{go_label(p)}" '
                f'aria-label="{esc(name)}"></a>')
    latest = max(C.PUBS, key=lambda p: (p['year'], -p['n']))
    panel = f'''<div class="panel a-{latest["area"]}" id="panel-{page}" style="--pc:{cols - panel_cols + 1};--ps:{panel_cols};--pr:{max(panel_rows, 1)}">
<p class="ro-k"><span class="ro-g">{glyph(latest)}</span><span class="ro-lab">Latest paper</span></p>
<p class="ro-y">{latest['year']}</p>
<p class="ro-m">{KIND[latest['kind']]} · {esc(AREA[latest['area']][0])}{' · in Russian' if latest['ru'] else ''}</p>
<p class="ro-t">{esc(latest['dtitle'])}</p>
<p class="ro-au">{esc(latest['authors'])}</p>
<p class="ro-v">{esc(latest['venue'])}</p>
<a class="ro-go" href="{href(latest, page)}">{go_label(latest)} <span aria-hidden="true">→</span></a>
</div>'''
    return f'''<div class="poster-box"><div class="poster" style="--cols:{cols};--rows:{rows};--axr:{rows + 1};--mpr:{cols + 2};--mlr:{cols + 3};--fr:{rows + 2};--lr:{rows + 3};--nc:{name_cols};--nr:{max(name_rows, 1)}" data-page="{page}">
<div class="field" aria-hidden="true"></div>
<div class="ident">{ident}</div>
<div class="cells" role="group" aria-label="{len(C.PUBS)} publications, {y0} to {y1}, oldest first; arrow keys move between them">
{''.join(cells)}
</div>
<div class="axis" aria-hidden="true">{''.join(axis)}</div>
{panel}
</div></div>'''


def key(C, page):
    """The programme stated as a key: the area buttons highlight their stratum."""
    esc = C.esc
    n = {k: sum(p['area'] == k for p in C.PUBS) for k, _, _ in AREAS}
    kinds = K.counts(C)
    tag = ('button type="button" class="ak" aria-pressed="false"', 'button') if page == 'home' else ('span class="ak"', 'span')
    areas = ''.join(f'<{tag[0]} data-a="{k}"><span class="g a-{k} k-journal" aria-hidden="true"></span>'
                    f'<span class="ak-n">{esc(nm)}</span> <span class="ct">{n[k]}</span></{tag[1]}>' for k, nm, _ in reversed(AREAS))
    grp = ' role="group" aria-label="Highlight an area"' if page == 'home' else ''
    forms = (f'<span class="fk"><span class="g k-journal" aria-hidden="true"></span>Journal <span class="ct">{kinds["journal"]}</span></span>'
             f'<span class="fk"><span class="g k-conference" aria-hidden="true"></span>Conference <span class="ct">{kinds["conference"]}</span></span>'
             f'<span class="fk"><span class="g k-preprint" aria-hidden="true"></span>Preprint <span class="ct">{kinds["preprint"]}</span></span>'
             f'<span class="fk"><span class="g k-journal ru" aria-hidden="true"></span>In Russian <span class="ct">{kinds["all"] - kinds["en"]}</span></span>')
    return (f'<div class="key{"" if page == "home" else " key-p"}" data-for="{page}"><p class="key-h">One cell per paper. Colour is the area, form is the kind.</p>'
            + (f'<div class="key-a"{grp}>{areas}</div>' if page == 'home' else '') + f'<div class="key-f">{forms}</div></div>')


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
{K.HEAD_JS}
<link rel="preload" href="fonts/schibsted-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="wrap bar">
<a class="brand" href="index.html"><span class="mark" aria-hidden="true"><i class="a-perf k-journal"></i><i class="a-mt k-conference"></i><i class="a-mpi k-conference"></i><i class="a-dist k-journal"></i></span><span class="bn">A. Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch to dark theme" aria-pressed="false"><span class="mode-i" aria-hidden="true"></span><span class="mode-l">Light</span><span class="mode-d">Dark</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="wrap">
<p>Set in Schibsted Grotesk. The poster is generated from the publication list. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{K.TOGGLE_JS}
{K.MAIL_JS}
<script src="mosaic.js"></script>
{extra_js}
</body>
</html>
'''


def head(n, title, hid, aside=''):
    return (f'<header class="sh"><span class="sn" aria-hidden="true">{n}</span><h2 id="{hid}">{title}</h2>'
            f'{f"<p class=sh-a>{aside}</p>" if aside else ""}</header>')


def minimap(C, area):
    """One area's papers on the same year grid as the poster, as a small multiple."""
    y0, y1 = min(p['year'] for p in C.PUBS), max(p['year'] for p in C.PUBS)
    cols = y1 - y0 + 1
    per = {}
    for p in sorted(C.PUBS, key=lambda p: KORD[p['kind']]):
        if p['area'] == area:
            per.setdefault(p['year'], []).append(p)
    rows = max(max(len([p for p in C.PUBS if p['area'] == a and p['year'] == y]) for y in range(y0, y1 + 1)) for a in ORDER)
    u = 12
    out = []
    for y in range(y0, y1 + 1):
        x = (y - y0) * u
        for r in range(rows):
            out.append(f'<circle cx="{x + 6}" cy="{(rows - r - 1) * u + 6}" r="1" class="d"/>')
        for i, p in enumerate(per.get(y, [])):
            cy = (rows - i - 1) * u
            cl = 'o' if p['ru'] else 'f'
            if p['kind'] == 'journal':
                out.append(f'<rect x="{x + 2}" y="{cy + 2}" width="8" height="8" class="{cl}"/>' if p['ru'] else
                           f'<rect x="{x + 1}" y="{cy + 1}" width="10" height="10" class="f"/>')
            else:
                out.append(f'<circle cx="{x + 6}" cy="{cy + 6}" r="{4 if p["ru"] else 5}" class="{cl}"/>')
    return (f'<svg class="mini a-{area}" viewBox="0 0 {cols * u} {rows * u}" aria-hidden="true" preserveAspectRatio="xMinYMax meet">'
            f'{"".join(out)}</svg><p class="mini-ax" aria-hidden="true"><span>{y0}</span><span>{y1}</span></p>')


def home(C, ctx):
    esc = C.esc
    nm = {k: sum(p['area'] == k for p in C.PUBS) for k, _, _ in AREAS}
    years = sorted({p['year'] for p in C.PUBS})
    ident = f'''<div class="id-top"><p class="kicker">Senior Research Fellow · National University of Singapore</p>
<h1 id="name">Alexey Paznikov</h1></div>
<p class="lede">I work on making parallel programs <strong>fast</strong> and <strong>correct</strong> on the machines they
actually run on: performance engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>'''
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS)
    now = ''.join(f'<li><span class="d">{d}</span><span class="w">{h}</span></li>' for d, h in K.now_items(C))
    areas = ''.join(f'''<div class="area a-{k}">
{minimap(C, k)}
<p class="area-n"><span class="num">{nm[k]}</span> papers</p>
<h3>{esc(n)}</h3><p>{esc(d)}</p></div>''' for k, n, d in reversed(AREAS))
    work = ''.join(
        f'<li class="a-{WORK_AREA[t]}"><span class="yr">{esc(y)}</span><h4>{esc(t)}</h4><p>{esc(d)}</p>'
        + (f'<a class="go" href="{u}" aria-label="{esc(t)}: {esc(lab)}">{esc(lab)}<span aria-hidden="true"> ↗</span></a>' if u else '')
        + '</li>' for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    diag = {'nn': fusion_diagram(C), 'gpu': warp_diagram(C), 'mem': capability_diagram(C)}
    plates = ''.join(f'''<a class="plate {key_}" href="{u}">
<span class="plate-d">{diag[key_]}</span>
<span class="plate-k">{esc(k)}</span>
<span class="plate-t">{esc(t)}</span>
<span class="plate-p">{esc(b)}</span>
<span class="plate-go">{esc(go)} <span aria-hidden="true">→</span></span>
</a>''' for k, t, b, u, go, key_ in K.courses(C))
    recent = ''.join(pub_li(C, p, tags=False) for p in sorted(C.PUBS, key=lambda p: p['n'], reverse=True)[:5])
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p></div><p class="pd">{esc(d)}</p></li>'
                  for y, r, o, d in C.POSITIONS)
    lists = [('Research grants, as principal investigator', C.GRANTS, True), ('Program committees and editorial boards', C.COMMITTEES, False),
             ('Honours and awards', C.HONORS, False)]
    svc = ''.join(f'<details{" open" if op else ""}><summary><span class="big">{len(L)}</span><span class="st">{esc(t)}</span></summary>'
                  f'<ul class="plain">{"".join(f"<li>{esc(x)}</li>" for x in L)}</ul></details>' for t, L, op in lists)
    kc = K.counts(C)
    body = f'''
<section class="hero" aria-labelledby="name">
<div class="wrap">
{poster(C, 'home', ident)}
{key(C, 'home')}
</div>
</section>

<section class="wrap intro" aria-label="Profiles and news">
<figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<div class="now"><h2 id="now-h">Now</h2><ul>{now}</ul></div>
<nav class="profiles" aria-label="Profiles"><h2>Elsewhere</h2><ul>{links}</ul></nav>
</section>

<section class="wrap sect" id="research" aria-labelledby="research-h">
{head('01', 'Research', 'research-h', f'{len(C.PUBS)} papers in four areas, {years[0]}–{years[-1]}')}
<div class="areas">{areas}</div>
<h3 class="sub">Selected work</h3>
<ul class="work">{work}</ul>
</section>

<section class="wrap sect" id="teaching" aria-labelledby="teaching-h">
{head('02', 'Teaching', 'teaching-h', 'Three interactive courses, 2026')}
<div class="plates">{plates}</div>
<div class="taught">
<p><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p><b>Supervision.</b> {K.SUPERVISION}</p>
</div>
</section>

<section class="wrap sect" id="publications" aria-labelledby="pubs-h">
{head('03', 'Publications', 'pubs-h', f'{kc["journal"]} journal · {kc["conference"]} conference · {kc["preprint"]} preprint')}
<ol class="biblio recent">{recent}</ol>
<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters <span aria-hidden="true">→</span></a></p>
</section>

<section class="wrap sect" id="experience" aria-labelledby="exp-h">
{head('04', 'Experience', 'exp-h')}
<ul class="cv">{pos}</ul>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</section>

<section class="wrap sect" id="service" aria-labelledby="svc-h">
{head('05', 'Funding and service', 'svc-h')}
<div class="svc">{svc}</div>
</section>

<section class="wrap sect" id="contact" aria-labelledby="ct-h">
{head('06', 'Contact', 'ct-h')}
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links()}</p>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body)


def pub_li(C, p, tags=True):
    t = ''
    if tags:
        t = (f' <span class="tag">{KIND[p["kind"]]}</span> <span class="tag a-{p["area"]}">{C.esc(AREA[p["area"]][0])}</span>'
             + (' <span class="tag">in Russian</span>' if p['ru'] else ''))
    return (f'<li id="p{p["n"]}" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}" data-area="{p["area"]}" data-n="{p["n"]}">'
            f'{glyph(p)}<span class="no">{p["year"] if not tags else p["n"]}</span>'
            f'<div><span class="t">{C.pub_html(p)}</span>{t}</div></li>')


def publications(C, ctx):
    esc = C.esc
    order = sorted(C.PUBS, key=lambda p: -p['n'])
    years = []
    for p in order:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    groups = ''.join(
        f'<section class="year" data-year="{y}" aria-label="{y}"><h2 class="yh">{y}</h2>'
        f'<ol class="biblio">{"".join(pub_li(C, p) for p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS)
    kc = K.counts(C)
    seg = lambda i, lab, opts: (f'<div class="seg" id="{i}" role="group" aria-label="{lab}">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-v="{v}">{t}</button>' for v, t in opts) + '</div>')
    na = {k: sum(p['area'] == k for p in C.PUBS) for k, _, _ in AREAS}
    areas = ('<div class="seg seg-a" id="area" role="group" aria-label="Area">' + ''.join(
        f'<button type="button" aria-pressed="false" data-v="{k}"><span class="g a-{k} k-journal" aria-hidden="true"></span>{C.esc(n)} '
        f'<span class="ct">{na[k]}</span></button>' for k, n, _ in reversed(AREAS)) + '</div>')
    # the filters sit in the poster's free top-left cells, beside the record they dim
    ident = f'''<div class="id-top"><p class="kicker">Alexey Paznikov · {span[0]}–{span[-1]}</p>
<h1 id="pt">Publications</h1></div>
<div class="filters" role="search" aria-label="Filter publications">
<div class="f-row"><label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off">
{seg('kind', 'Kind', [('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')])}</div>
<div class="f-row">{areas}</div>
<div class="f-row"><label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite">{kc['all']} of {kc['all']}</span></div>
</div>'''
    body = f'''
<section class="hero pubs-hero" aria-labelledby="pt">
<div class="wrap">
{poster(C, 'pubs', ident)}
{key(C, 'pubs')}
<p class="pubs-lede">{len(C.PUBS)} journal articles, conference papers and preprints, newest first and numbered from the
newest. The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
</div>
</section>
<div class="wrap list">
<p class="empty" id="empty" hidden>No publication matches these filters. <button type="button" id="clear">Clear the filters</button></p>
{groups}
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    classify(C)
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'mosaic.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

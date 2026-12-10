"""theme_prism.py: the Prism design. An airy editorial page in Instrument Serif and Instrument Sans. Its signature is a
diffracting tree, the structure behind the concurrent pools in his papers: tokens toggle left and right at each
balancer and spread evenly over the leaves, like light through a prism. render(C, out, ctx) writes the variant."""
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'prism'

SUNMOON = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" '
           'stroke="currentColor" stroke-width="1.5"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/></svg>')
ARROW = '<svg class="arr" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 13L13 3M6 3h7v7" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
RARROW = '<svg class="arr" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'


def tree_svg():
    """A depth-3 diffracting tree: 7 balancers, 8 leaves. Node coordinates are data attributes for prism.js."""
    W, top, dy = 320, 16, 44
    lv = [[W / 2], [80, 240], [40, 120, 200, 280]]
    leaves = [20 + 40 * i for i in range(8)]
    ly = top + 3 * dy + 6
    edges, nodes = [], []
    for d, xs in enumerate(lv):
        for i, x in enumerate(xs):
            y = top + d * dy
            kids = lv[d + 1][2 * i:2 * i + 2] if d < 2 else leaves[2 * i:2 * i + 2]
            ky = top + (d + 1) * dy if d < 2 else ly
            for k in kids:
                edges.append(f'<path d="M{x} {y}L{k} {ky}" class="e"/>')
            nodes.append(f'<g class="bal" data-d="{d}" data-i="{i}" transform="translate({x} {y})"><circle r="7.5"/>'
                         f'<path class="tog" d="M0 0L-4.5 6"/></g>')
    bins = ''.join(f'<g class="bin" data-leaf="{i}" transform="translate({x} {ly})"><path d="M-12 0H12" class="lip"/></g>'
                   for i, x in enumerate(leaves))
    return (f'<svg class="dtree" viewBox="0 -6 {W} {ly + 52}" role="img" aria-labelledby="dt-cap">'
            f'<path d="M{W / 2} -6V{top}" class="e"/>{"".join(edges)}{bins}{"".join(nodes)}<g class="tokens"></g></svg>')


def shell(C, ctx, title, desc, current, body, extra_js=''):
    items = (('Research', 'index.html#work'), ('Teaching', 'index.html#teaching'), ('Publications', 'publications.html'),
             ('Contact', 'index.html#contact'))
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for t, h in items)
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
<link rel="preload" href="fonts/instrserif-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
{ctx.banner}
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="mast-in">
<a class="brand" href="index.html">Alexey <i>Paznikov</i></a>
<nav aria-label="Site">{nav}</nav>
<button class="tbtn" type="button" id="theme" aria-label="Switch light or dark theme">{SUNMOON}</button>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<p class="colo">Set in Instrument Serif and Instrument Sans. The tree on the first page is a diffracting tree: each balancer
sends tokens alternately left and right, so the leaves fill evenly.</p>
<p>{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)}<br><a href="https://github.com/apaznikov">github.com/apaznikov</a><br><span class="muted">Last updated December 2026</span></p>
</div></footer>
{K.TOGGLE_JS}
{K.MAIL_JS}
{extra_js}
</body>
</html>
'''


def pub_li(C, p, year=False):
    s = K.split(p['text'])
    kind = 'Journal' if p['kind'] == 'journal' else 'Conference'
    meta = f'<span class="k k-{p["kind"]}">{kind}</span>' + ('<span class="k k-ru">in Russian</span>' if p['ru'] else '')
    if s:
        a, t, v = s
        sep, ven = K.venue_clean(v)
        pt = (f'<span class="ti">{C.esc(t)}</span><span class="au">{C.mark_self(a.strip())}</span>'
              f'<span class="ve"><span class="sep">{C.esc(sep)}</span>{C.esc(ven)}</span>')
    else:
        pt = f'<span class="au">{C.mark_self(p["text"])}</span>'
    y = f'<span class="pyr">{p["year"]}</span>' if year else ''
    return (f'<li class="pub" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}">{y}<div class="pt">{pt}</div>'
            f'<div class="meta">{meta}</div></li>')


def home(C, ctx):
    links = ''.join(K.link(t, h) for t, h in C.LINKS)
    work = ''.join(
        f'<li><span class="wy">{C.esc(y)}</span><h3>{C.esc(t)}</h3><p>{C.esc(d)}</p>'
        + (f'<a href="{u}">{C.esc(lab)}{ARROW}</a>' if u else '<span></span>') + '</li>'
        for k, y, t, d, u, lab in C.WORK)
    pos = ''.join(f'<li><span class="wy">{C.esc(y)}</span><div><h3>{C.esc(r)}</h3><p class="org">{C.esc(o)}</p>'
                  f'<p>{C.esc(d)}</p></div></li>' for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{C.esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{C.esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{C.esc(h)}</li>' for h in C.HONORS)
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(pub_li(C, p, year=True) for p in recent)
    body = f'''
<section class="hero wrap" aria-labelledby="name">
<div class="hero-text">
<p class="role">Senior Research Fellow <span class="dot" aria-hidden="true"></span> National University of Singapore</p>
<h1 id="name"><span>Alexey</span> <i>Paznikov</i></h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. At NUS I build compiler analyses for fast data-race detection and the LLVM toolchain for a capability-based RISC-V processor.</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<div class="hero-side">
<figure class="photo"><img src="photo-480.webp" width="240" height="320" alt="Portrait of Alexey Paznikov"></figure>
<figure class="tree" id="tree">{tree_svg()}
<figcaption id="dt-cap">A diffracting tree, from my papers on concurrent pools (2017–2020): each balancer alternates
left and right, so the leaves fill evenly.<span class="hint"> Click to send a token.</span></figcaption></figure>
</div>
</section>

<section class="wrap now" aria-labelledby="now-h">
<h2 id="now-h" class="eyebrow">Now</h2>
<ul>
<li><span class="wy">Dec 2026</span><p><a href="{C.TUTORIAL}">Memory safety in hardware</a>: an interactive tutorial with exercises and an auto-grader.</p></li>
<li><span class="wy">Nov 2026</span><p><a href="https://doi.org/10.1145/3828523.3857050">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.</p></li>
<li><span class="wy">2024–</span><p>Compilers and data-race detection at NUS.</p></li>
</ul>
</section>

<section class="wrap sec" id="work" aria-labelledby="work-h">
<h2 id="work-h" class="big">Research</h2>
<div class="areas">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
<h3 class="eyebrow sub">Selected work</h3>
<ul class="work">{work}</ul>
</section>

<section class="wrap sec" id="teaching" aria-labelledby="teach-h">
<h2 id="teach-h" class="big">Teaching</h2>
<a class="feature" href="{C.TUTORIAL}">
<span class="f-k">Teaching artefact, 2026</span>
<span class="f-t">Memory safety <i>in hardware</i></span>
<span class="f-d">Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an FPGA board, on
x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader that runs in the browser.</span>
<span class="f-go">Open the tutorial{RARROW}</span>
</a>
<div class="teach">
<div><h3 class="eyebrow">Courses taught</h3><p class="courses">Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++)</p></div>
<div><h3 class="eyebrow">Supervision</h3><p>More than 30 bachelor and master students, 3 PhD students.</p></div>
</div>
</section>

<section class="wrap sec" aria-labelledby="pubs-h">
<h2 id="pubs-h" class="big">Recent publications</h2>
<ol class="publist recent">{sel}</ol>
<p class="all"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{RARROW}</a></p>
</section>

<section class="wrap sec" aria-labelledby="exp-h">
<h2 id="exp-h" class="big">Experience</h2>
<ol class="cv">{pos}</ol>
<p class="edu"><span class="eyebrow">Education</span> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a></p>
</section>

<section class="wrap sec" aria-labelledby="svc-h">
<h2 id="svc-h" class="big">Funding and service</h2>
<div class="svc">
<details open><summary>Research grants, as PI <span class="n">{len(C.GRANTS)}</span></summary><ul>{grants}</ul></details>
<details><summary>Program committees and editorial boards <span class="n">{len(C.COMMITTEES)}</span></summary><ul>{comm}</ul></details>
<details><summary>Honours and awards <span class="n">{len(C.HONORS)}</span></summary><ul>{hon}</ul></details>
</div>
</section>

<section class="wrap sec contact" id="contact" aria-labelledby="ct-h">
<h2 id="ct-h" class="big">Contact</h2>
<p class="mail">{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)}</p>
<p class="links">{K.link('GitHub', 'https://github.com/apaznikov')}{K.link('LinkedIn', 'https://www.linkedin.com/in/apaznikov/')}{K.link('Google Scholar', 'https://scholar.google.com/citations?user=eRU91YoAAAAJ')}{K.link('DBLP', 'https://dblp.org/pid/296/1351.html')}{K.link('DBLP (second profile)', 'https://dblp.org/pid/272/7356.html')}{K.link('ORCID', 'https://orcid.org/0000-0002-3735-6882')}{K.link('Telegram blog (in Russian)', 'https://t.me/sysproghub')}</p>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel systems; '
                 'data-race detection.', 'index.html', body, '<script src="prism.js"></script>')


def publications(C, ctx):
    n = K.counts(C)
    years = sorted({p['year'] for p in C.PUBS}, reverse=True)
    groups = ''.join(
        f'<section class="yg" aria-labelledby="y{y}"><h2 id="y{y}" class="yh">{y if y else "n.d."}</h2>'
        f'<ol class="publist">{"".join(pub_li(C, p) for p in C.PUBS if p["year"] == y)}</ol></section>' for y in years)
    body = f'''
<div class="wrap pubs-head">
<p class="role">Alexey Paznikov <span class="dot" aria-hidden="true"></span> Publications</p>
<h1>Publi<i>cations</i></h1>
<p class="lede">{n["all"]} journal articles and conference papers, newest first. The 2020 online-first entry of the Journal of Supercomputing paper is folded into
its 2021 volume. The 2013 thesis is <a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">available as a PDF</a>.</p>
</div>
<div class="filters-wrap"><div class="wrap filters" role="search" aria-label="Filter publications">
<label class="search"><span class="sr-only">Search titles, venues and co-authors</span>
<input id="q" type="search" placeholder="Search by title, venue or co-author" autocomplete="off"><kbd aria-hidden="true">/</kbd></label>
<div class="seg" role="group" aria-label="Kind">
<button type="button" data-kind-btn data-v="all" aria-pressed="true">All</button><button type="button" data-kind-btn data-v="journal" aria-pressed="false">Journal</button><button type="button" data-kind-btn data-v="conference" aria-pressed="false">Conference</button>
</div>
<label class="ck"><input type="checkbox" id="en"><span>English only</span></label>
<output id="count" class="count" aria-live="polite">{n["all"]}</output>
</div></div>
<div class="wrap pubs-body">
{groups}
<p id="empty" class="empty" hidden>Nothing matches these filters. <button type="button" id="reset">Clear filters</button></p>
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {n["all"]} publications of Alexey Paznikov, with search and filters.',
                 'publications.html', body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'prism.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

"""theme_floorplan.py: the Floorplan design. The first screen is a die: the hero is the server core, and every other
block on the die delegates to it, as in remote core locking (pointing at a block sends its request over the
interconnect to the core). Below the die the page reads like a datasheet. render(C, out, ctx) writes the variant."""
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'floorplan'

THEME_ICON = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2" '
              'fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 5v14M5 12h7" stroke="currentColor" stroke-width="1.6"/>'
              '<path d="M12 5h5a2 2 0 0 1 2 2v12h-7z" fill="currentColor"/><path d="M9 1.5v3.5M15 1.5v3.5M9 19v3.5M15 19v3.5M1.5 9H5M1.5 15H5M19 9h3.5M19 15h3.5" '
              'stroke="currentColor" stroke-width="1.6"/></svg>')
ARROW = '<svg class="arr" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'


def shell(C, ctx, title, desc, current, body, extra_js=''):
    items = (('Work', 'index.html#work'), ('Teaching', 'index.html#teaching'), ('Publications', 'publications.html'),
             ('Experience', 'index.html#experience'), ('Contact', 'index.html#contact'))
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
<link rel="preload" href="fonts/geist-300-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
{ctx.banner}
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="mast-in">
<a class="brand" href="index.html"><span class="chip" aria-hidden="true"></span>Alexey Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<button class="tbtn" type="button" id="theme" aria-label="Switch light or dark theme">{THEME_ICON}</button>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<p><span class="lbl">Colophon</span> Set in Geist and Martian Mono. The first screen is drawn as a die: the hero is the
server core, and pointing at any other block sends its request over the interconnect to that core, as in remote core
locking.</p>
<p>{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)} · <a href="https://github.com/apaznikov">github.com/apaznikov</a><br>Last updated December 2026</p>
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
    tags = f'<span class="tag t-{p["kind"]}">{kind}</span>' + ('<span class="tag t-ru">RU</span>' if p['ru'] else '')
    if s:
        a, t, v = s
        sep, ven = K.venue_clean(v)
        pt = (f'<span class="ti">{C.esc(t)}</span><span class="au">{C.mark_self(a.strip())}</span>'
              f'<span class="ve"><span class="sep">{C.esc(sep)}</span>{C.esc(ven)}</span>')
    else:
        pt = f'<span class="au">{C.mark_self(p["text"])}</span>'
    y = f'<span class="pyr">{p["year"]}</span>' if year else ''
    return (f'<li class="pub" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}">{y}<div class="pt">{pt}</div>'
            f'<div class="tags">{tags}</div></li>')


def home(C, ctx):
    links = ''.join(K.link(t, h) for t, h in C.LINKS)
    work = ''.join(
        f'<li class="w-{k}"><span class="wy">{C.esc(y)}</span><div><h3>{C.esc(t)}</h3><p>{C.esc(d)}</p></div>'
        + (f'<a href="{u}">{C.esc(lab)}{ARROW}</a>' if u else '') + '</li>'
        for k, y, t, d, u, lab in C.WORK)
    pos = ''.join(f'<li><span class="wy">{C.esc(y)}</span><div><h3>{C.esc(r)}</h3><p class="org">{C.esc(o)}</p>'
                  f'<p>{C.esc(d)}</p></div></li>' for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{C.esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{C.esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{C.esc(h)}</li>' for h in C.HONORS)
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(pub_li(C, p, year=True) for p in recent)
    body = f'''
<div class="die-wrap wrap">
<div class="die" id="die">
<svg class="noc" id="noc" aria-hidden="true"></svg>
<section class="blk core" id="core" aria-labelledby="name" data-label="server core">
<div class="core-text">
<p class="role"><span class="role-r">Senior Research Fellow</span><span class="role-o">National University of Singapore</span></p>
<h1 id="name">Alexey Paznikov</h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. At NUS I build compiler analyses for fast data-race detection and the LLVM toolchain for a capability-based RISC-V processor.</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<figure class="photo"><img src="photo-480.webp" width="240" height="320" alt="Portrait of Alexey Paznikov"></figure>
</section>
<section class="blk now" data-label="client" aria-labelledby="now-h">
<h2 id="now-h" class="blk-h">Now</h2>
<ul><li><span class="wy">Dec 2026</span><a href="{C.TUTORIAL}">Memory safety in hardware</a>: an interactive tutorial with exercises and an auto-grader.</li>
<li><span class="wy">Nov 2026</span><a href="https://doi.org/10.1145/3828523.3857050">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.</li>
<li><span class="wy">2024–</span>Compilers and data-race detection at NUS.</li></ul>
</section>
<section class="blk area a1" data-label="client" aria-labelledby="a1"><h2 id="a1" class="blk-h">Performance engineering</h2>
<p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></section>
<section class="blk area a2" data-label="client" aria-labelledby="a2"><h2 id="a2" class="blk-h">HPC and MPI</h2>
<p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></section>
<section class="blk area a3" data-label="client" aria-labelledby="a3"><h2 id="a3" class="blk-h">Multithreading</h2>
<p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></section>
</div>
<p class="die-cap" aria-hidden="true"><span class="lbl">Floorplan</span> Every block delegates to one server core, as in remote core locking. Point at a block.</p>
</div>

<div class="sheet wrap">
<section class="row" id="work" aria-labelledby="work-h">
<h2 id="work-h" class="sec"><span class="lbl">Selected work</span></h2>
<ul class="work">{work}</ul>
</section>

<section class="row" id="teaching" aria-labelledby="teach-h">
<h2 id="teach-h" class="sec"><span class="lbl">Teaching</span></h2>
<div>
<a class="feature" href="{C.TUTORIAL}">
<span class="f-k">Teaching artefact · 2026</span>
<span class="f-t">Memory safety in hardware</span>
<span class="f-d">Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an FPGA board, on
x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader that runs in the browser.</span>
<span class="f-go">Open the tutorial{ARROW}</span>
</a>
<dl class="kv">
<dt>Courses taught</dt><dd>Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++)</dd>
<dt>Supervision</dt><dd>More than 30 bachelor and master students, 3 PhD students.</dd>
</dl>
</div>
</section>

<section class="row" aria-labelledby="pubs-h">
<h2 id="pubs-h" class="sec"><span class="lbl">Recent publications</span></h2>
<div><ol class="publist recent">{sel}</ol>
<p class="all"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p></div>
</section>

<section class="row" id="experience" aria-labelledby="exp-h">
<h2 id="exp-h" class="sec"><span class="lbl">Experience</span></h2>
<div><ol class="work cv">{pos}</ol>
<p class="edu"><b>Education</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a></p></div>
</section>

<section class="row" aria-labelledby="svc-h">
<h2 id="svc-h" class="sec"><span class="lbl">Funding and service</span></h2>
<div class="svc">
<details open><summary>Research grants, as PI<span class="n">{len(C.GRANTS)}</span></summary><ul>{grants}</ul></details>
<details><summary>Program committees and editorial boards<span class="n">{len(C.COMMITTEES)}</span></summary><ul>{comm}</ul></details>
<details><summary>Honours and awards<span class="n">{len(C.HONORS)}</span></summary><ul>{hon}</ul></details>
</div>
</section>

<section class="row" id="contact" aria-labelledby="ct-h">
<h2 id="ct-h" class="sec"><span class="lbl">Contact</span></h2>
<div class="contact">
<p class="mail">{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)}</p>
<p class="links">{K.link('GitHub', 'https://github.com/apaznikov')}{K.link('LinkedIn', 'https://www.linkedin.com/in/apaznikov/')}{K.link('Google Scholar', 'https://scholar.google.com/citations?user=eRU91YoAAAAJ')}{K.link('DBLP', 'https://dblp.org/pid/296/1351.html')}{K.link('DBLP (second profile)', 'https://dblp.org/pid/272/7356.html')}{K.link('ORCID', 'https://orcid.org/0000-0002-3735-6882')}{K.link('Telegram blog (in Russian)', 'https://t.me/sysproghub')}</p>
</div>
</section>
</div>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel systems; '
                 'data-race detection.', 'index.html', body, '<script src="floorplan.js"></script>')


def publications(C, ctx):
    n = K.counts(C)
    years = sorted({p['year'] for p in C.PUBS}, reverse=True)
    groups = ''.join(
        f'<section class="yg" aria-labelledby="y{y}"><h2 id="y{y}" class="yh">{y if y else "n.d."}</h2>'
        f'<ol class="publist">{"".join(pub_li(C, p) for p in C.PUBS if p["year"] == y)}</ol></section>' for y in years)
    body = f'''
<div class="wrap pubs-head">
<p class="role"><span class="role-r">Alexey Paznikov</span><span class="role-o">Publications</span></p>
<h1>Publications</h1>
<p class="lede">{n["all"]} journal articles and conference papers, newest first. The 2020 online-first entry of the Journal of Supercomputing paper is folded into
its 2021 volume. The 2013 thesis is <a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">available as a PDF</a>.</p>
</div>
<div class="filters-wrap"><div class="wrap filters" role="search" aria-label="Filter publications">
<label class="search"><span class="sr-only">Search titles, venues and co-authors</span>
<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M13 13l4.5 4.5" stroke="currentColor" stroke-width="1.8"/></svg>
<input id="q" type="search" placeholder="Search title, venue, co-author" autocomplete="off"><kbd aria-hidden="true">/</kbd></label>
<div class="seg" role="group" aria-label="Kind">
<button type="button" data-kind-btn data-v="all" aria-pressed="true">All</button><button type="button" data-kind-btn data-v="journal" aria-pressed="false">Journal</button><button type="button" data-kind-btn data-v="conference" aria-pressed="false">Conference</button>
</div>
<label class="ck"><input type="checkbox" id="en"><span>English only</span></label>
<output id="count" class="count" aria-live="polite">{n["all"]}</output>
</div></div>
<div class="wrap pubs-body">
{groups}
<p id="empty" class="empty" hidden>No publication matches these filters. <button type="button" id="reset">Clear filters</button></p>
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {n["all"]} publications of Alexey Paznikov, with search and filters.',
                 'publications.html', body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'floorplan.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

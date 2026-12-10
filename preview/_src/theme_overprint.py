"""theme_overprint.py: the Overprint design. A two-colour risograph print: the name is printed in two inks slightly
out of register, like two threads writing one location without a lock; pointing at it brings the inks into register.
render(C, out, ctx) writes the variant."""
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'overprint'

MOON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="9.5" cy="12" r="6.5" class="i1"/>'
        '<circle cx="14.5" cy="12" r="6.5" class="i2"/></svg>')
ARROW = '<svg class="arr" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
REG = ('<svg class="reg" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="12" cy="12" r="6"/>'
       '<path d="M12 0v24M0 12h24"/></svg>')


def op(text_html, cls='op'):
    """A heading printed in two inks: the real text plus an aria-hidden second impression."""
    return f'<span class="{cls}"><span class="ink1">{text_html}</span><span class="ink2" aria-hidden="true">{text_html}</span></span>'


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
<link rel="preload" href="fonts/bricolage-300-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
{ctx.banner}
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="mast-in">
<a class="mark" href="index.html" aria-label="Alexey Paznikov, home">{op('AP', 'op op-mark')}<span class="mark-name">Alexey Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
<button class="tbtn" type="button" id="theme" aria-label="Switch light or dark theme">{MOON}</button>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<p class="colophon"><b>Colophon.</b> Set in Bricolage Grotesque and Space Mono, in black, one blue ink and a red second
impression. The name is printed slightly out of register, like two threads writing one location without a lock; point at
it to bring the inks into register.</p>
<p class="foot-links">{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)} · <a href="https://github.com/apaznikov">github.com/apaznikov</a> · Last updated December 2026</p>
</div></footer>
{K.TOGGLE_JS}
{K.MAIL_JS}
<script src="overprint.js"></script>
{extra_js}
</body>
</html>
'''


def pub_li(C, p, compact=False):
    s = K.split(p['text'])
    kind = 'Journal' if p['kind'] == 'journal' else 'Conference'
    tags = f'<span class="tag t-{p["kind"]}">{kind}</span>' + ('<span class="tag t-ru">in Russian</span>' if p['ru'] else '')
    if s:
        a, t, v = s
        sep, ven = K.venue_clean(v)
        pt = (f'<span class="ti">{C.esc(t)}</span> <span class="au">{C.mark_self(a.strip())}</span> '
              f'<span class="ve"><span class="sep">{C.esc(sep)}</span>{C.esc(ven)}</span>')
    else:
        pt = f'<span class="au">{C.mark_self(p["text"])}</span>'
    yr = f'<span class="pyr">{p["year"]}</span>' if compact else ''
    return (f'<li class="pub" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}">{yr}<div class="pt">{pt}</div>'
            f'<div class="tags">{tags}</div></li>')


def home(C, ctx):
    links = ''.join(K.link(t, h, 'pill') for t, h in C.LINKS)
    work = ''.join(
        f'<article class="card c-{k}"><p class="card-h"><span class="kind">{k}</span><span class="yr">{C.esc(y)}</span></p>'
        f'<h3>{C.esc(t)}</h3><p>{C.esc(d)}</p>'
        + (f'<a class="more" href="{u}">{C.esc(lab)}{ARROW}</a>' if u else '') + '</article>'
        for k, y, t, d, u, lab in C.WORK)
    pos = ''.join(f'<li><span class="yr">{C.esc(y)}</span><div><h3>{C.esc(r)}</h3><p class="org">{C.esc(o)}</p>'
                  f'<p>{C.esc(d)}</p></div></li>' for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{C.esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{C.esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{C.esc(h)}</li>' for h in C.HONORS)
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(pub_li(C, p, compact=True) for p in recent)
    body = f'''
<section class="hero wrap" aria-labelledby="name">
<div class="hero-text">
<p class="role"><span>Senior Research Fellow</span><span>National University of Singapore</span></p>
<h1 id="name" class="name">{op('Alexey<br>Paznikov')}</h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. At NUS I build compiler analyses for fast <em>data-race detection</em> and the LLVM toolchain for a capability-based RISC-V processor.</p>
<nav class="pills" aria-label="Profiles">{links}</nav>
</div>
<figure class="photo"><div class="duo"><img src="photo-480.webp" width="240" height="320" alt="Portrait of Alexey Paznikov"></div>
{REG}{REG}</figure>
</section>

<section class="wrap now" aria-labelledby="now-h">
<h2 id="now-h" class="sh"><span>Now</span></h2>
<ul class="now-list">
<li><span class="yr">Dec 2026</span><p><a href="{C.TUTORIAL}">Memory safety in hardware</a>: an interactive tutorial with exercises and an auto-grader.</p></li>
<li><span class="yr">Nov 2026</span><p><a href="https://doi.org/10.1145/3828523.3857050">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.</p></li>
<li><span class="yr">2024–</span><p>Compilers and data-race detection at NUS.</p></li>
</ul>
</section>

<section class="wrap" id="work" aria-labelledby="work-h">
<h2 id="work-h" class="sh"><span>Selected work</span></h2>
<div class="cards">{work}</div>
<div class="areas">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
</section>

<section class="wrap" id="teaching" aria-labelledby="teach-h">
<h2 id="teach-h" class="sh"><span>Teaching</span></h2>
<a class="feature" href="{C.TUTORIAL}">
<span class="f-k">Teaching artefact · 2026</span>
<span class="f-t">Memory safety in hardware</span>
<span class="f-d">Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an FPGA board, on
x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader that runs in the browser.</span>
<span class="f-go">Open the tutorial{ARROW}</span>
</a>
<div class="teach-cols">
<div><h3>Courses taught</h3><ul class="courses"><li>Parallel Programming</li><li>Computer Systems</li><li>Performance Engineering (Compiler Optimisation)</li><li>Parallel Computing Technologies</li><li>Object-oriented Programming (C++)</li></ul></div>
<div><h3>Supervision</h3><p>More than 30 bachelor and master students, 3 PhD students.</p></div>
</div>
</section>

<section class="wrap" aria-labelledby="pubs-h">
<h2 id="pubs-h" class="sh"><span>Recent publications</span></h2>
<ol class="publist recent">{sel}</ol>
<p><a class="big-more" href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>
</section>

<section class="wrap" aria-labelledby="exp-h">
<h2 id="exp-h" class="sh"><span>Experience</span></h2>
<ol class="cv">{pos}</ol>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a></p>
</section>

<section class="wrap" aria-labelledby="svc-h">
<h2 id="svc-h" class="sh"><span>Funding and service</span></h2>
<div class="svc">
<details open><summary>Research grants, as PI <span class="n">{len(C.GRANTS)}</span></summary><ul>{grants}</ul></details>
<details><summary>Program committees and editorial boards <span class="n">{len(C.COMMITTEES)}</span></summary><ul>{comm}</ul></details>
<details><summary>Honours and awards <span class="n">{len(C.HONORS)}</span></summary><ul>{hon}</ul></details>
</div>
</section>

<section class="wrap contact" id="contact" aria-labelledby="ct-h">
<h2 id="ct-h" class="sh"><span>Contact</span></h2>
<p class="mail">{K.link('Email', 'mailto:', inner=K.MAIL_TEXT)}</p>
<p class="pills">{K.link('GitHub', 'https://github.com/apaznikov', 'pill')}{K.link('LinkedIn', 'https://www.linkedin.com/in/apaznikov/', 'pill')}{K.link('Google Scholar', 'https://scholar.google.com/citations?user=eRU91YoAAAAJ', 'pill')}{K.link('DBLP', 'https://dblp.org/pid/296/1351.html', 'pill')}{K.link('DBLP (second profile)', 'https://dblp.org/pid/272/7356.html', 'pill')}{K.link('ORCID', 'https://orcid.org/0000-0002-3735-6882', 'pill')}{K.link('Telegram blog (in Russian)', 'https://t.me/sysproghub', 'pill')}</p>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel systems; '
                 'data-race detection.', 'index.html', body)


def publications(C, ctx):
    n = K.counts(C)
    years = sorted({p['year'] for p in C.PUBS}, reverse=True)
    groups = ''
    for y in years:
        ps = [p for p in C.PUBS if p['year'] == y]
        items = ''.join(pub_li(C, p) for p in ps)
        groups += (f'<section class="yg" aria-labelledby="y{y}"><h2 id="y{y}" class="yh"><span class="yn">{y if y else "n.d."}</span>'
                   f'<span class="yc" aria-hidden="true">{len(ps)}</span></h2><ol class="publist">{items}</ol></section>')
    body = f'''
<section class="wrap pubs-head" aria-labelledby="ph">
<p class="role"><span>Alexey Paznikov</span><span>Publications</span></p>
<h1 id="ph" class="name name-s">{op('Publications')}</h1>
<p class="lede">{n["all"]} journal articles and conference papers, newest first. The 2020 online-first entry of the Journal of Supercomputing paper is folded into
its 2021 volume. The 2013 thesis is <a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">available as a PDF</a>.</p>
</section>
<div class="filters-wrap"><div class="wrap filters" role="search" aria-label="Filter publications">
<label class="search"><span class="sr-only">Search titles, venues and co-authors</span>
<input id="q" type="search" placeholder="Search: title, venue, co-author" autocomplete="off"><kbd aria-hidden="true">/</kbd></label>
<div class="seg" role="group" aria-label="Kind">
<button type="button" data-kind-btn data-v="all" aria-pressed="true">All</button><button type="button" data-kind-btn data-v="journal" aria-pressed="false">Journal</button><button type="button" data-kind-btn data-v="conference" aria-pressed="false">Conference</button>
</div>
<label class="ck"><input type="checkbox" id="en"><span>English only</span></label>
<output id="count" class="count" aria-live="polite">{n["all"]}</output>
</div></div>
<div class="wrap pubs-body">
{groups}
<p id="empty" class="empty" hidden>No publication matches. <button type="button" id="reset">Clear the filters</button></p>
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {n["all"]} publications of Alexey Paznikov, with search and filters.',
                 'publications.html', body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'overprint.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

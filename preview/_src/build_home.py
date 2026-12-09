#!/usr/bin/env python3
"""build_home.py SITE_DIR OUT_DIR: the Blueprint preview of the personal homepage.

Reads the current index.html in SITE_DIR for its lists (publications, honours, committees, grants), so nothing in
them is retyped; positions and links are taken from the same page. Writes OUT_DIR/index.html and
OUT_DIR/publications.html plus styles, fonts and the photo.
"""
import html
import re
import shutil
import sys
from pathlib import Path

SITE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).resolve().parent
TUTORIAL = 'https://apaznikov.github.io/memory-safety-in-hardware/'


def esc(s):
    return html.escape(s, quote=True)


def text_lines(page):
    t = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', page, flags=re.S)
    t = re.sub(r'<(br|/p|/li|/h\d|/div|/tr)[^>]*>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n') if l.strip()]


L = text_lines((SITE / 'index.html').read_text(encoding='utf-8'))


def section(start, stops):
    i = max(k for k, l in enumerate(L) if l == start)
    j = min([k for k, l in enumerate(L) if k > i and any(l.startswith(s) for s in stops)] + [len(L)])
    return L[i + 1:j]


def pubs():
    out, kind = [], None
    for l in section('Journal Articles', ('Program Committees',)):
        if l in ('Journal Articles', 'Conference Proceedings'):
            kind = 'journal' if l.startswith('Journal') else 'conference'
            continue
        if kind is None:
            kind = 'journal'
        if len(l) < 40:
            continue
        y = re.findall(r'\b(20[0-2]\d)\b', l)
        out.append({'text': l, 'kind': kind, 'year': int(y[0]) if y else 0, 'ru': '(in Russian)' in l})
    # the J. Supercomputing paper is listed twice: as a 2020 journal entry (online first) and as the 2021 volume
    dup = [p for p in out if 'self-organized maps' in p['text']]
    if len(dup) == 2:
        out.remove(min(dup, key=lambda p: p['year']))
    return out


PUBS = pubs()
HONORS = [l for l in section('Honors & Awards', ('Selected Publications', 'Journal Articles')) if len(l) > 20]
COMMITTEES = [l for l in section('Program Committees & Journal Editorial Boards', ('Research Grants',)) if len(l) > 20]
GRANTS = [l for l in section('Research Grants', ('Attended', 'Schools')) if len(l) > 20]
assert len(PUBS) > 40 and HONORS and COMMITTEES and GRANTS, (len(PUBS), len(HONORS), len(COMMITTEES), len(GRANTS))

POSITIONS = [
    ('2024–', 'Senior Research Fellow', 'National University of Singapore', 'Efficient data-race detection algorithms and software.'),
    ('2016–2023', 'Associate Professor & Senior Researcher', 'Saint Petersburg Electrotechnical University “LETI”',
     'Parallel programming, computer systems and performance engineering; LLVM data-layout passes; MPI RMA collectives and relaxed distributed data structures; scalable locks. Supervised more than 30 bachelor and master students and 6 PhD students.'),
    ('2021', 'Senior Research Engineer (part-time consultant)', 'Huawei', 'Data layout optimisation; LLVM-based static analysis.'),
    ('2011–2018', 'Research Scientist', 'Rzhanov Institute of Semiconductor Physics SB RAS',
     'Mapping MPI programs to distributed systems; decentralised scheduling for multiclusters and grids; collectives and profiling for Chapel.'),
    ('2009–2016', 'Associate Professor', 'Siberian State University of Telecommunications and Information Sciences',
     'Parallel computing, distributed systems, C++; designed and administered computer clusters.'),
    ('2011', 'Software Engineer (intern)', 'Intel', 'Interoperability of Intel ArBB, Cilk Plus and TBB.'),
]
WORK = [
    ('research', '2024–', 'Efficient data-race detection', 'Algorithms and tools for detecting data races, at NUS.', None, None),
    ('tutorial', '2026', 'Memory safety in hardware', 'Nine C bugs on four machines, every output recorded; exercises and a grader.', TUTORIAL, 'open the tutorial'),
    ('code', '2021–2023', 'Data layout optimisation in LLVM', 'Profile-guided structure splitting, peeling and field reordering.', 'https://github.com/apaznikov/dlo-llvm', 'github.com/apaznikov/dlo-llvm'),
    ('code', '2022–2024', 'Collectives for MPI RMA', 'Collective operations in the one-sided communication model.', 'https://github.com/apaznikov/rmacoll', 'github.com/apaznikov/rmacoll'),
    ('code', '2018–2024', 'Relaxed distributed data structures', 'Queues and pools over MPI remote memory access.', 'https://github.com/apaznikov/mpi-relaxed', 'github.com/apaznikov/mpi-relaxed'),
    ('code', '2017–2021', 'Delegation-based locks', 'Remote core locking and its NUMA-aware variants.', 'https://bitbucket.org/apaznikov/rcl', 'bitbucket.org/apaznikov/rcl'),
]
LINKS = [('Email', 'mailto:apaznikov@gmail.com'), ('GitHub', 'https://github.com/apaznikov'),
         ('LinkedIn', 'https://www.linkedin.com/in/apaznikov/'), ('Telegram blog', 'https://t.me/sysproghub'),
         ('Publications', 'publications.html')]

LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true" width="28" height="28"><rect x="1" y="1" width="30" height="30" rx="8" '
        'fill="none" stroke="var(--cap)" stroke-width="1.5" opacity=".55"/><path d="M10 8H7v16h3" fill="none" stroke="var(--cap)" '
        'stroke-width="2.6" stroke-linecap="round"/><path d="M22 8h3v16h-3" fill="none" stroke="var(--cap)" stroke-width="2.6" '
        'stroke-linecap="round" stroke-dasharray="2.5 3"/><rect x="12.5" y="13" width="7" height="6" rx="1.5" fill="var(--access)"/></svg>')
SUN = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'


def shell(title, desc, current, body):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Home', 'index.html'), ('Research', 'index.html#work'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="stylesheet" href="home.css">
</head>
<body>
<div class="preview-banner">Preview of a redesigned homepage. <a href="../index.html">The current site is here.</a></div>
<header class="top"><div class="bar">
<a class="brand" href="index.html">{LOGO}<span>Alexey Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
<button class="icon-btn" type="button" id="theme" aria-label="Switch light or dark theme">{SUN}</button>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap"><p>Last updated December 2026 · <a href="https://github.com/apaznikov">github.com/apaznikov</a></p></div></footer>
<script>
(function(){{var b=document.getElementById('theme'),r=document.documentElement;
function eff(){{var a=r.getAttribute('data-theme');if(a)return a;return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}}
b.addEventListener('click',function(){{var n=eff()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{{localStorage.setItem('home-theme',n)}}catch(e){{}}}});}})();
</script>
{'<script src="pubs.js"></script>' if current == 'publications.html' else ''}
</body>
</html>
'''


def capability_diagram():
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="4" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="0 0 420 150" class="capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="5" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="148" class="code">p[16]</text></svg>')


def home():
    links = ''.join(f'<a href="{h}">{t}</a>' for t, h in LINKS)
    work = ''.join(
        f'<article class="blk"><div class="blk-h"><span class="badge {k}">{k}</span><span class="yr">{esc(y)}</span></div>'
        f'<h3>{esc(t)}</h3><p>{esc(d)}</p>'
        + (f'<a class="next" href="{u}">{esc(lab)} →</a>' if u else '') + '</article>'
        for k, y, t, d, u, lab in WORK)
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><b>{esc(r)}</b>, {esc(o)}<p>{esc(d)}</p></div></li>' for y, r, o, d in POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in HONORS)
    recent = sorted(PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(f'<li><span class="yr">{p["year"]}</span><span>{mark_self(p["text"])}</span></li>' for p in recent)
    body = f'''
<section class="hero wrap">
<div class="hero-text">
<span class="kicker">Senior Research Fellow · National University of Singapore</span>
<h1>Alexey Paznikov</h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. At NUS I design efficient data-race detection algorithms and tools.</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<figure class="photo-sheet"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov">
<figcaption>fig. 1</figcaption></figure>
</section>

<section class="wrap now" aria-labelledby="now-h">
<h2 id="now-h"><span class="n">00</span>Now</h2>
<ul class="dated">
<li><span class="yr">2024–</span><span>Data-race detection algorithms and software at NUS.</span></li>
<li><span class="yr">Dec 2026</span><span><a href="{TUTORIAL}">Memory safety in hardware</a>: an interactive tutorial with exercises and an auto-grader.</span></li>
</ul>
</section>

<section class="wrap" id="work" aria-labelledby="work-h">
<h2 id="work-h"><span class="n">01</span>Selected work</h2>
<div class="blocks">{work}</div>
<div class="areas">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
</section>

<section class="wrap" id="teaching" aria-labelledby="teach-h">
<h2 id="teach-h"><span class="n">02</span>Teaching</h2>
<a class="feature" href="{TUTORIAL}">
<div class="feature-text"><span class="kicker">Teaching artefact · 2026</span><h3>Memory safety in hardware</h3>
<p>Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an FPGA board, on
x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader that runs in the
browser.</p><span class="next">Open the tutorial →</span></div>
<div class="feature-fig">{capability_diagram()}</div></a>
<p class="courses">Courses taught: Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) ·
Parallel Computing Technologies · Object-oriented Programming (C++). Supervision: more than 30 bachelor and master
students, 6 PhD students.</p>
</section>

<section class="wrap" aria-labelledby="pubs-h">
<h2 id="pubs-h"><span class="n">03</span>Recent publications</h2>
<ul class="dated pubs">{sel}</ul>
<p><a class="next" href="publications.html">All {len(PUBS)} publications, with filters →</a></p>
</section>

<section class="wrap" aria-labelledby="exp-h">
<h2 id="exp-h"><span class="n">04</span>Experience</h2>
<ul class="timeline">{pos}</ul>
<p class="edu"><b>Education</b> · Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="../publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</section>

<section class="wrap" aria-labelledby="svc-h">
<h2 id="svc-h"><span class="n">05</span>Funding and service</h2>
<details open><summary>Research grants, as principal investigator ({len(GRANTS)})</summary><ul class="plain">{grants}</ul></details>
<details><summary>Program committees and editorial boards ({len(COMMITTEES)})</summary><ul class="plain">{comm}</ul></details>
<details><summary>Honours and awards ({len(HONORS)})</summary><ul class="plain">{hon}</ul></details>
</section>

<section class="wrap" id="contact" aria-labelledby="ct-h">
<h2 id="ct-h"><span class="n">06</span>Contact</h2>
<p class="contact"><span class="mono">apaznikov@gmail.com</span> · <a href="https://github.com/apaznikov">GitHub</a> ·
<a href="https://www.linkedin.com/in/apaznikov/">LinkedIn</a> · <a href="https://t.me/sysproghub">Telegram blog (in Russian)</a></p>
</section>
'''
    return shell('Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel systems; '
                 'data-race detection.', 'index.html', body)


def mark_self(t):
    e = esc(t)
    return re.sub(r'(Paznikov,? ?A\.?(?: ?A\.)?|Paznikov A\.A\.|PaznikovA\.)', r'<b>\1</b>', e)


def publications():
    years = sorted({p['year'] for p in PUBS}, reverse=True)
    groups = ''
    for y in years:
        items = ''.join(f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="badge {p["kind"]}">{p["kind"]}</span>'
                        f'{" <span class=\"badge ru\">ru</span>" if p["ru"] else ""}<span class="t">{mark_self(p["text"])}</span></li>'
                        for p in PUBS if p['year'] == y)
        groups += f'<section class="year" data-year="{y}"><h2>{y if y else "undated"}</h2><ul>{items}</ul></section>'
    body = f'''
<section class="wrap pubs-page">
<span class="kicker">Publications</span>
<h1>All publications</h1>
<p class="lede">{len(PUBS)} journal articles and conference papers, newest first, as listed on the current site. The
2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button></div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" class="mono" aria-live="polite"></span>
</div>
{groups}
</section>
'''
    return shell('Publications · Alexey Paznikov', f'All {len(PUBS)} publications, with filters.', 'publications.html', body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'fonts').mkdir(exist_ok=True)
    for f in (HERE / 'fonts').iterdir():
        shutil.copy2(f, OUT / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'photo-480.webp'):
        shutil.copy2(HERE / n, OUT / n)
    (OUT / 'index.html').write_text(home(), encoding='utf-8')
    (OUT / 'publications.html').write_text(publications(), encoding='utf-8')
    print(f'{len(PUBS)} publications, {len(GRANTS)} grants, {len(COMMITTEES)} committees, {len(HONORS)} honours -> {OUT}')


main()

"""theme_monograph.py: "Monograph", a Swiss typographic CV. A heavy grotesque masthead (Archivo), a serif text face
(Source Serif 4), one accent (International Klein-like blue), black rules, a 12-column grid with section labels in
the margin. No decorative chart: the signature is the typography and the reverse-numbered publication record."""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'monograph'


def numbered(C):
    """Publications newest first; each gets a fixed reverse number [N]..[1], shared by both pages."""
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    n = len(order)
    return [(n - i, p) for i, p in enumerate(order)]


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html">A. Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme"><span class="mode-l">Light</span><span class="mode-d">Dark</span></button>
</div><div class="progress" aria-hidden="true"></div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="wrap">
<p>Set in Archivo and Source Serif 4. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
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


def label(n, title, hid):
    return f'<div class="label"><div class="lab"><span class="folio">{n}</span><h2 id="{hid}">{title}</h2></div></div>'


def pub_item(C, n, p, tags=True):
    t = ''
    if tags:
        t = f' <span class="tag">{p["kind"]}</span>' + (' <span class="tag">in Russian</span>' if p['ru'] else '')
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">[{n}]</span>'
            f'<div><span class="t">{C.mark_self(p["text"])}</span>{t}</div></li>')


def home(C, ctx):
    esc = C.esc
    links = ''.join(C.link(t, h) for t, h in C.LINKS)
    work = ''.join(
        f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
        + (f'<a class="go" href="{u}" aria-label="{esc(t)}: {esc(lab)}">{esc(lab)}<span aria-hidden="true"> ↗</span></a>' if u else '<span class="go"></span>')
        + '</li>' for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    recent = ''.join(pub_item(C, n, p, tags=False) for n, p in numbered(C)[:5])
    body = f'''
<section class="wrap mast" aria-labelledby="name">
<h1 id="name"><span>Alexey</span> <span>Paznikov</span></h1>
<div class="intro">
<figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<div class="who">
<p class="role">Senior Research Fellow<br>National University of Singapore</p>
<p class="lede">I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run
on: performance engineering, compilers, MPI and multithreading. At NUS I build compiler analyses for fast data-race
detection and the LLVM toolchain for a capability-based RISC-V processor.</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<aside class="now" aria-labelledby="now-h">
<h2 id="now-h">Now</h2>
<dl>
<dt>Dec 2026</dt><dd><a href="{C.TUTORIAL}">Memory safety in hardware</a>: an interactive tutorial with exercises and an auto-grader.</dd>
<dt>Nov 2026</dt><dd><a href="https://doi.org/10.1145/3828523.3857050">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.</dd>
<dt>2024–</dt><dd>Compilers and data-race detection at NUS.</dd>
</dl>
</aside>
</div>
</section>

<section class="wrap row" id="research" aria-labelledby="research-h">
{label('01', 'Research', 'research-h')}
<div class="body">
<div class="areas">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
<h3 class="sub">Selected work</h3>
<ul class="ledger">{work}</ul>
</div>
</section>

<section class="wrap row" id="teaching" aria-labelledby="teaching-h">
{label('02', 'Teaching', 'teaching-h')}
<div class="body">
<a class="plate" href="{C.TUTORIAL}">
<span class="plate-k">Teaching artefact · 2026</span>
<span class="plate-t">Memory safety in hardware</span>
<span class="plate-p">Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an
FPGA board, on x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader
that runs in the browser.</span>
<span class="plate-go">Open the tutorial <span aria-hidden="true">→</span></span>
</a>
<p class="courses"><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p class="courses"><b>Supervision.</b> More than 30 bachelor and master students, 3 PhD students.</p>
</div>
</section>

<section class="wrap row" aria-labelledby="pubs-h">
{label('03', 'Publications', 'pubs-h')}
<div class="body">
<ol class="biblio">{recent}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters <span aria-hidden="true">→</span></a></p>
</div>
</section>

<section class="wrap row" aria-labelledby="exp-h">
{label('04', 'Experience', 'exp-h')}
<div class="body">
<ul class="ledger cv">{pos}</ul>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</div>
</section>

<section class="wrap row" aria-labelledby="svc-h">
{label('05', 'Funding and service', 'svc-h')}
<div class="body">
<details open><summary><span>Research grants, as PI</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>
</div>
</section>

<section class="wrap row" id="contact" aria-labelledby="ct-h">
{label('06', 'Contact', 'ct-h')}
<div class="body">
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact"><a href="https://github.com/apaznikov">GitHub</a> · <a href="https://www.linkedin.com/in/apaznikov/">LinkedIn</a> · <a href="https://scholar.google.com/citations?user=eRU91YoAAAAJ">Google Scholar</a> · <a href="https://dblp.org/pid/296/1351.html">DBLP</a> · <a href="https://dblp.org/pid/272/7356.html">DBLP (second profile)</a> · <a href="https://orcid.org/0000-0002-3735-6882">ORCID</a> ·
<a href="https://t.me/sysproghub">Telegram blog (in Russian)</a></p>
</div>
</section>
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
        f'<section class="year row" data-year="{y}"><div class="label"><div class="lab"><h2>{y if y else "undated"}</h2></div></div>'
        f'<ol class="biblio body">{"".join(pub_item(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    body = f'''
<section class="wrap mast pubs-mast" aria-labelledby="pt">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles and conference papers, {span[0]}–{span[-1]}, newest first and numbered
from the newest. The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal">Journal</button><button type="button" aria-pressed="false" data-v="conference">Conference</button></div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</section>
<div class="wrap">{groups}</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

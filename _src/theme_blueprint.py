"""theme_blueprint.py: the Blueprint design (the tutorial's visual family). render(C, out, ctx) writes the variant."""
import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'blueprint'


LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true" width="28" height="28"><rect x="1" y="1" width="30" height="30" rx="8" '
        'fill="none" stroke="var(--cap)" stroke-width="1.5" opacity=".55"/><path d="M10 8H7v16h3" fill="none" stroke="var(--cap)" '
        'stroke-width="2.6" stroke-linecap="round"/><path d="M22 8h3v16h-3" fill="none" stroke="var(--cap)" stroke-width="2.6" '
        'stroke-linecap="round" stroke-dasharray="2.5 3"/><rect x="12.5" y="13" width="7" height="6" rx="1.5" fill="var(--access)"/></svg>')
SUN = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'


def ver(name):
    # a content hash in the URL: Pages caches assets for 10 minutes, so a changed file gets a new URL
    return f'{name}?v={hashlib.sha256((ASSETS / name).read_bytes()).hexdigest()[:10]}'


def shell(C, ctx, title, desc, current, body):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Home', 'index.html'), ('Research', 'index.html#work'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', 'Alexey-Paznikov-CV.pdf'), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="stylesheet" href="{ver('home.css')}">
</head>
<body>
{ctx.banner}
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
{C.MAIL_JS}
{f'<script src="{ver("pubs.js")}"></script>' if current == 'publications.html' else ''}
</body>
</html>
'''


def capability_diagram(C):
    x = lambda k: 26 + k * 20
    cells = ''.join(f'<rect x="{x(k) + 1.5}" y="70" width="17" height="30" rx="4" class="{"in" if k < 16 else "out"}"/>' for k in range(19))
    return (f'<svg viewBox="0 0 420 150" class="capdiag" role="img" aria-label="A capability over a 16-byte buffer; the access at byte 16 is refused">'
            f'<path d="M{x(0)} 66V44H{x(16)}V66" class="br"/><text x="{x(0)}" y="36" class="lab">p · [base, base+16)</text>{cells}'
            f'<rect x="{x(16) + 1}" y="69" width="18" height="32" rx="5" class="ref"/>'
            f'<path d="M{x(16) + 10} 136V110" class="probe"/><path d="M{x(16) + 4} 116l6 -9l6 9z" class="probe-head"/>'
            f'<text x="{x(16) - 10}" y="148" class="code">p[16]</text></svg>')


def warp_diagram(C):
    x = lambda k: 26 + k * 12
    def row(y, on, cls):
        return ''.join(f'<rect x="{x(k)}" y="{y}" width="10" height="22" rx="2.5" class="{cls if on(k) else "idle"}"/>' for k in range(32))
    return ('<svg viewBox="0 0 420 150" class="warpdiag" role="img" aria-label="One warp of 32 lanes runs both sides of a branch, one after the other">'
            '<text x="26" y="22" class="code">if (lane &lt; 16) a(); else b();</text>'
            f'<text x="26" y="48" class="lab">pass 1 · a()</text>{row(54, lambda k: k < 16, "on")}'
            f'<text x="26" y="104" class="lab">pass 2 · b()</text>{row(110, lambda k: k >= 16, "on2")}'
            f'<path d="M{x(16) - 1} 50V136" class="cut"/></svg>')


def fusion_diagram(C):
    # relu(x @ W + b) in the course's SSA notebook look: grey input pills, three operation pills of
    # one kernel's hue, and the kernel's dashed frame
    def pill(x, y, w, lab, cls):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" class="{cls}"/>'
                f'<text x="{x + w / 2:g}" y="{y + 16}" class="{cls}t">{lab}</text>')
    return ('<svg viewBox="30 4 380 166" class="nndiag" role="img" aria-label="relu(x @ W + b) as a graph: three operations fused into one kernel">'
            '<text x="40" y="18" class="code">%5 = relu(x @ W + b)</text>'
            '<path d="M84 56H196M84 98C140 98 150 62 196 60M84 140C140 140 150 104 196 102M248 68V86M248 110V128" class="e"/>'
            + pill(40, 44, 44, 'x', 'in') + pill(40, 86, 44, 'W', 'in') + pill(40, 128, 44, 'b', 'in')
            + pill(196, 44, 104, '%3 @', 'op') + pill(196, 86, 104, '%4 +', 'op') + pill(196, 128, 104, '%5 relu', 'op')
            + '<rect x="182" y="32" width="132" height="132" rx="12" class="k"/>'
            '<text x="326" y="102" class="lab">one kernel</text></svg>')


def home(C, ctx):
    links = ''.join(C.link(t, h) for t, h in C.LINKS)
    work = ''.join(
        f'<article class="blk"><div class="blk-h"><span class="badge {k}">{k}</span><span class="yr">{C.esc(y)}</span></div>'
        f'<h3>{C.esc(t)}</h3><p>{C.esc(d)}</p>'
        + (f'<a class="next" href="{u}">{C.esc(lab)} →</a>' if u else '') + '</article>'
        for k, y, t, d, u, lab in C.WORK)
    pos = ''.join(f'<li><span class="yr">{C.esc(y)}</span><div><b>{C.esc(r)}</b>, {C.esc(o)}<p>{C.esc(d)}</p></div></li>' for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{C.esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{C.esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{C.esc(h)}</li>' for h in C.HONORS)
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(f'<li><span class="yr">{p["year"]}</span><span>{C.pub_html(p)}</span></li>' for p in recent)
    body = f'''
<section class="hero wrap">
<div class="hero-text">
<span class="kicker">Senior Research Fellow · National University of Singapore</span>
<h1>Alexey Paznikov</h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. At NUS I build compiler analyses for fast data-race detection and the LLVM toolchain for a capability-based RISC-V processor.</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<figure class="photo-sheet"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov">
<figcaption>fig. 1</figcaption></figure>
</section>

<section class="wrap now" aria-labelledby="now-h">
<h2 id="now-h"><span class="n">00</span>Now</h2>
<ul class="dated">
<li><span class="yr">Dec 2026</span><span><a href="{C.NN_COURSE}">Compiling neural networks</a>: an interactive course on how compilers turn models into fast code, in English and Russian.</span></li>
<li><span class="yr">Dec 2026</span><span><a href="{C.GPU_COURSE}">GPU from the inside</a>: an interactive course on how GPUs run programs, in English and Russian.</span></li>
<li><span class="yr">Dec 2026</span><span><a href="{C.TUTORIAL}">Memory Safety with Hardware Capabilities</a>: an interactive tutorial with exercises and an auto-grader.</span></li>
<li><span class="yr">Nov 2026</span><span><a href="https://doi.org/10.1145/3828523.3857050">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.</span></li>
<li><span class="yr">2024–</span><span>Compilers and data-race detection at NUS.</span></li>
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
<div class="features">
<a class="feature" href="{C.TUTORIAL}">
<div class="feature-text"><span class="kicker">Interactive tutorial · 2026</span><h3>Memory Safety with Hardware Capabilities</h3>
<p>Nine short C programs with classic memory errors, run on a capability processor in QEMU and on an FPGA board, on
x86-64 and under AddressSanitizer. Step-through replays, a fault-line decoder, exercises and a grader that runs in the
browser.</p><span class="next">Open the tutorial →</span></div>
<div class="feature-fig">{capability_diagram(C)}</div></a>
<a class="feature die" href="{C.GPU_COURSE}">
<div class="feature-text"><span class="kicker">Interactive course · 2026</span><h3>GPU from the inside</h3>
<p>How a GPU runs a program, in thirteen chapters: warps and divergence, coalescing, shared memory, reduction, matrix
multiply, tensor cores, fusion, the roofline, streams, FlashAttention, a compiler backend and data races. Simulators,
live WebGPU benches in the reader's browser and CUDA runs recorded on an RTX 2080 Ti; exercises and an instructors'
page. In English and Russian.</p><span class="next">Open the course →</span></div>
<div class="feature-fig">{warp_diagram(C)}</div></a>
<a class="feature notebook" href="{C.NN_COURSE}">
<div class="feature-text"><span class="kicker">Interactive course · 2026</span><h3>Compiling neural networks</h3>
<p>How a model becomes fast code, in sixteen chapters: graph capture, a toy compiler built on the page, graph passes,
fusion, loop schedules, the polyhedral view, matmul on a CPU, MLIR, code generation, Triton on a GPU, autotuning,
dynamic shapes and quantisation, attention, and real compilers side by side. Live runs in the reader's browser beside
recorded CPU, MLIR, PyTorch and Triton runs; exercises and an instructors' page. In English and Russian.</p><span class="next">Open the course →</span></div>
<div class="feature-fig">{fusion_diagram(C)}</div></a>
</div>
<p class="courses">Courses taught: Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) ·
Parallel Computing Technologies · Object-oriented Programming (C++). Supervision: more than 30 bachelor and master
students, 3 PhD students.</p>
</section>

<section class="wrap" aria-labelledby="pubs-h">
<h2 id="pubs-h"><span class="n">03</span>Recent publications</h2>
<ul class="dated pubs">{sel}</ul>
<p><a class="next" href="publications.html">All {len(C.PUBS)} publications, with filters →</a></p>
</section>

<section class="wrap" aria-labelledby="exp-h">
<h2 id="exp-h"><span class="n">04</span>Experience</h2>
<ul class="timeline">{pos}</ul>
<p class="edu"><b>Education</b> · Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</section>

<section class="wrap" aria-labelledby="svc-h">
<h2 id="svc-h"><span class="n">05</span>Funding and service</h2>
<details open><summary>Research grants, as PI ({len(C.GRANTS)})</summary><ul class="plain">{grants}</ul></details>
<details><summary>Program committees and editorial boards ({len(C.COMMITTEES)})</summary><ul class="plain">{comm}</ul></details>
<details><summary>Honours and awards ({len(C.HONORS)})</summary><ul class="plain">{hon}</ul></details>
</section>

<section class="wrap" id="contact" aria-labelledby="ct-h">
<h2 id="ct-h"><span class="n">06</span>Contact</h2>
<p class="contact"><a class="mono" href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a> · <a href="https://github.com/apaznikov">GitHub</a> ·
<a href="https://www.linkedin.com/in/apaznikov/">LinkedIn</a> · <a href="https://scholar.google.com/citations?user=eRU91YoAAAAJ">Google Scholar</a> · <a href="https://dblp.org/pid/296/1351.html">DBLP</a> · <a href="https://dblp.org/pid/272/7356.html">DBLP (second profile)</a> · <a href="https://orcid.org/0000-0002-3735-6882">ORCID</a> · <a href="https://t.me/sysproghub">Telegram blog (in Russian)</a></p>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel systems; '
                 'data-race detection.', 'index.html', body)


def publications(C, ctx):
    years = sorted({p['year'] for p in C.PUBS}, reverse=True)
    groups = ''
    for y in years:
        items = ''.join(f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="badge {p["kind"]}">{p["kind"]}</span>'
                        f'{" <span class=\"badge ru\">ru</span>" if p["ru"] else ""}<span class="t">{C.pub_html(p)}</span></li>'
                        for p in C.PUBS if p['year'] == y)
        groups += f'<section class="year" data-year="{y}"><h2>{y if y else "undated"}</h2><ul>{items}</ul></section>'
    body = f'''
<section class="wrap pubs-page">
<span class="kicker">Publications</span>
<h1>All publications</h1>
<p class="lede">{len(C.PUBS)} journal articles and conference papers, newest first. The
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
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html', body)




def render(C, out, ctx):
    # fonts/ and photo-480.webp live in the site root and are not regenerated
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

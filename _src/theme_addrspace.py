"""theme_addrspace.py: "Address space". The page drawn as a memory map: a single strip whose coloured regions are the
page's sections. The page gets one address per entry it lists (a news item, a profile link, a project, a course, a paper,
a position, a grant, a contact link); a section's region is [base, end) over its entries, drawn to scale, so the hex
ticks are counts, not ornament. Publications counts all of its papers, not only the five shown on the homepage.
Entries are marked data-a in the markup and counted here at build time. The strip is the navigation: a sticky rail on
wide screens, a sticky bar on phones; a capability bracket frames the region of the section in view.
publications.html uses the same strip with one address per paper and one region per year. Bricolage Grotesque for
text, Martian Mono for addresses; a warm paper ground and a deep espresso dark mode."""
import html as H
import re
import shutil
import homekit as K
from theme_blueprint import capability_diagram, warp_diagram, fusion_diagram
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'addrspace'
W = 2                       # hex digits of an address: 0x00 (the page lists fewer than 256 entries)
TOKEN = re.compile(r'\{\{A:([a-z0-9]+):([be])\}\}')

HOME_REGIONS = [('now', 'Now'), ('research', 'Research'), ('teaching', 'Teaching'), ('publications', 'Publications'),
                ('experience', 'Experience'), ('service', 'Funding and service'), ('contact', 'Contact')]
SHORT = {'service': 'Service'}
TAUGHT = ['Parallel Programming', 'Computer Systems', 'Performance Engineering (Compiler Optimisation)',
          'Parallel Computing Technologies', 'Object-oriented Programming (C++)']

ARROW = ('<svg class="arr" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" '
         'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
OUT = ('<svg class="arr" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5" '
       'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MOON = ('<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path class="i-sun" d="M12 7.5a4.5 4.5 0 1 0 0 9a4.5 4.5 0 0 0 0-9zM12 2v2.2M12 19.8V22M2 12h2.2M19.8 12H22M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6" '
        'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path class="i-moon" d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>')


def hx(n):
    return f'0x{n:0{W}x}'


ENTRY = re.compile(r'<[a-z0-9]+ [^>]*\bdata-a[ >=]')


def measure(main, ids, override=None):
    """-> {id: (base, end)}: each <section id=...> of main spans one address per entry (an element marked data-a);
    override gives a section's count when it stands for more entries than it shows (Publications: every paper)."""
    starts = [main.index(f'<section id="{i}"') for i in ids] + [len(main)]
    out, base = {}, 0
    for j, i in enumerate(ids):
        n = len(ENTRY.findall(main[starts[j]:starts[j + 1]]))
        n = (override or {}).get(i, n)
        assert n > 0, i
        out[i] = (base, base + n)
        base += n
    assert base < 16 ** W, base
    return out


def fill(main, bounds):
    out = TOKEN.sub(lambda m: hx(bounds[m.group(1)][0 if m.group(2) == 'b' else 1]), main)
    assert '{A:' not in out and '{{' not in out, 'an address token was left unfilled'
    return out


def strip(regions, bounds, label, note):
    """The address-space strip: an ordered list of links, one per region, its height proportional to its entries.
    A tick on the right edge marks every entry (a longer one every tenth in a long region)."""
    items = []
    for key, name, cls in regions:
        b, e = bounds[key]
        size = e - b
        cuts = ''.join(f'<i{" class=\"maj\"" if size >= 20 and k % 10 == 0 else ""} style="top:{100 * k / size:.2f}%"></i>'
                       for k in range(1, size))
        short = SHORT.get(key, name)
        items.append(
            f'<li class="{cls}" style="flex-grow:{size}">'
            f'<a class="reg" href="#{key}" data-b="{b}" data-e="{e}" data-name="{H.escape(short)}" '
            f'aria-label="{H.escape(name)}, entries {hx(b)} to {hx(e)}">'
            f'<span class="t">{hx(b)}</span><span class="cuts" aria-hidden="true">{cuts}</span>'
            f'<span class="n">{H.escape(short)}</span></a></li>')
    last = bounds[regions[-1][0]][1]
    return f'''<nav class="map" aria-label="{H.escape(label)}">
<div class="bar"><ol>{''.join(items)}</ol><span class="t t-end" aria-hidden="true">{hx(last)}</span>
<div class="cap" aria-hidden="true"><b class="ptr"></b></div></div>
<p class="map-note">{note}</p>
</nav>'''


def shell(C, ctx, title, desc, current, rail, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Home', 'index.html'), ('Publications', 'publications.html'), ('CV', K.CV),
                               ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
{K.HEAD_JS}
<link rel="preload" href="fonts/bricolage-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/martian-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="top-in">
<a class="brand" href="index.html"><span class="mark" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span>Alexey Paznikov</a>
<nav class="site" aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme">{MOON}</button>
</div></header>
<div class="frame">
<aside class="rail">{rail}</aside>
<main id="main">{body}</main>
</div>
<footer class="foot"><div class="foot-in">
<p>Set in Bricolage Grotesque and Martian Mono. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{K.TOGGLE_JS}
{C.MAIL_JS}
<script src="addrspace.js"></script>
{extra_js}
</body>
</html>
'''


def sec_head(key, title, hid, extra=''):
    return (f'<header class="sh"><p class="addr"><span class="sr-only">Entries </span>[{{{{A:{key}:b}}}}, {{{{A:{key}:e}}}})</p>'
            f'<h2 id="{hid}">{title}</h2></header>{extra}')


def home(C, ctx):
    esc = C.esc
    links = ''.join(C.link(t, h, 'chip') for t, h in C.LINKS).replace('<a class="chip"', '<a class="chip" data-a')
    now = ''.join(f'<li data-a><span class="d">{d}</span><span>{h}</span></li>' for d, h in K.now_items(C))
    work = ''.join(
        f'<li data-a><span class="yr">{esc(y)}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p>'
        + (f'<a class="go" href="{u}">{esc(lab)}{OUT}</a>' if u else '') + '</div></li>'
        for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    figs = {'mem': capability_diagram(C), 'gpu': warp_diagram(C), 'nn': fusion_diagram(C)}
    host = lambda u: u.replace('https://', '').rstrip('/')
    cards = ''.join(f'''<article class="course {key}" data-a>
<div class="course-t"><p class="kick">{esc(k)}</p>
<h3><a href="{u}">{esc(t)}</a></h3>
<p>{esc(b)}</p>
<p class="cta"><span>{esc(go)}{ARROW}</span><span class="url">{esc(host(u))}</span></p></div>
<div class="course-f">{figs[key]}</div>
</article>''' for k, t, b, u, go, key in K.courses(C))
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    pubs = ''.join(f'<li><span class="yr">{p["year"]}</span><span class="cit">{C.pub_html(p)}</span></li>' for p in recent)
    pos = ''.join(f'<li data-a><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li data-a>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li data-a>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li data-a>{esc(h)}</li>' for h in C.HONORS)
    main = f'''<section id="now" class="sec hero r-now" aria-labelledby="name">
<div class="hero-top"><p class="role">Senior Research Fellow · National University of Singapore</p>
<p class="addr"><span class="sr-only">Entries </span>[{{{{A:now:b}}}}, {{{{A:now:e}}}})</p></div>
<div class="hero-id">
<div class="hero-t">
<h1 id="name">Alexey Paznikov</h1>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<nav class="chips" aria-label="Profiles">{links}</nav>
</div>
<figure class="photo"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
</div>
<div class="now">
<h2 class="now-h" id="now-h">Now</h2>
<ul class="dated">{now}</ul>
</div>
</section>

<section id="research" class="sec r-research" aria-labelledby="research-h">
{sec_head('research', 'Research', 'research-h')}
<div class="areas">
<div data-a><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div data-a><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div data-a><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
<h3 class="sub">Selected work</h3>
<ul class="work">{work}</ul>
</section>

<section id="teaching" class="sec r-teaching" aria-labelledby="teaching-h">
{sec_head('teaching', 'Teaching', 'teaching-h', '<p class="sh-l">Three interactive courses, each in the colours of its own site.</p>')}
<div class="courses">{cards}</div>
<div class="taught">
<div><b>Courses taught</b><ul class="inl">{''.join(f'<li data-a>{c}</li>' for c in TAUGHT)}</ul></div>
<div><b>Supervision</b><p>{K.SUPERVISION}</p></div>
</div>
</section>

<section id="publications" class="sec r-publications" aria-labelledby="pubs-h">
{sec_head('publications', 'Publications', 'pubs-h')}
<ol class="recent">{pubs}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>
</section>

<section id="experience" class="sec r-experience" aria-labelledby="exp-h">
{sec_head('experience', 'Experience', 'exp-h')}
<ul class="cv">{pos}</ul>
<p class="edu" data-a><b>Education</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</section>

<section id="service" class="sec r-service" aria-labelledby="svc-h">
{sec_head('service', 'Funding and service', 'svc-h')}
<details open><summary><span>Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>
</section>

<section id="contact" class="sec r-contact" aria-labelledby="ct-h">
{sec_head('contact', 'Contact', 'ct-h')}
<p class="mail"><a data-a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links().replace('<a href', '<a data-a href')} · <a data-a href="{K.CV}">CV (PDF)</a></p>
</section>'''
    ids = [k for k, _ in HOME_REGIONS]
    bounds = measure(main, ids, {'publications': len(C.PUBS)})
    rail = strip([(k, n, 'r-' + k) for k, n in HOME_REGIONS], bounds, 'Sections of this page, drawn as an address space',
                 f'One address for each entry the page lists: a link, a project, a course, a paper, a position. '
                 f'Each section is a region of its entries, drawn to scale; Publications holds all {len(C.PUBS)} papers.'
                 '<span class="js-only"> The bracket marks the section in view.</span>')
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', rail, fill(main, bounds))


def publications(C, ctx):
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    years = []
    for p in order:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    n = len(order)
    groups, k = '', n
    for y, items in years:
        lis = ''
        for p in items:
            tags = f'<span class="tag {p["kind"]}">{p["kind"]}</span>' + ('<span class="tag ru">in Russian</span>' if p['ru'] else '')
            lis += (f'<li data-a data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">[{k}]</span>'
                    f'<div><span class="cit">{C.pub_html(p)}</span> {tags}</div></li>')
            k -= 1
        groups += (f'<section id="y{y}" class="sec year" data-year="{y}" aria-labelledby="h{y}">'
                   f'<header class="yh"><h2 id="h{y}">{y if y else "undated"}</h2>'
                   f'<p class="addr"><span class="sr-only">Entries </span>[{{{{A:y{y}:b}}}}, {{{{A:y{y}:e}}}})</p>'
                   f'<p class="yc">{len(items)} {"paper" if len(items) == 1 else "papers"}</p></header>'
                   f'<ol class="biblio">{lis}</ol></section>')
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    cnt = K.counts(C)
    main = f'''<div class="pmast r-publications">
<p class="role"><a href="index.html">Alexey Paznikov</a></p>
<h1>Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first and numbered
from the newest. The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search publications</label><input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off">
<div class="seg" id="kind" role="group" aria-label="Kind"><button type="button" aria-pressed="true" data-v="all">All <span>{cnt['all']}</span></button><button type="button" aria-pressed="false" data-v="journal">Journal <span>{cnt['journal']}</span></button><button type="button" aria-pressed="false" data-v="conference">Conference <span>{cnt['conference']}</span></button><button type="button" aria-pressed="false" data-v="preprint">Preprint <span>{cnt['preprint']}</span></button></div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</span>
</div>
</div>
<div class="empty" id="empty" hidden><p><b>No publications match.</b> Nothing in the list fits this search and these filters.</p>
<button type="button" id="clear">Clear search and filters</button></div>
{groups}'''
    ids = [f'y{y}' for y, _ in years]
    bounds = measure(main, ids)
    rail = strip([(f'y{y}', str(y), 'r-year' + (' alt' if j % 2 else '')) for j, (y, _) in enumerate(years)], bounds,
                 'Publication years, drawn as an address space',
                 'One address per paper, newest first; each year is a region of its papers, drawn to scale.'
                 '<span class="js-only"> Years the filters empty are left unmapped.</span>')
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.',
                 'publications.html', rail, fill(main, bounds), '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'addrspace.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

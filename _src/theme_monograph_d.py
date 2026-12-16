"""theme_monograph_d.py: "Monograph D", Monograph C pushed further. The Swiss typographic CV keeps its identity (the
blue surname, Archivo over Source Serif, black rules, a 12-column grid with numbered labels in the margin, the three
course plates with their diagrams) and gains one idea carried by colour: the publication record. A Klein-blue band
under the masthead sets all 54 papers as squares in their years; pointing, tapping, dragging or the arrow keys bring
any paper up in the band's card. The same record heads the publications page, where it lights up whatever the search
and filters leave and jumps to a year when tapped.

Text comes from content.py (C) and homekit.py (K); the short labels of this design are in LABELS below."""
import hashlib
import shutil
from pathlib import Path

import homekit as K
import theme_blueprint as B
from theme_monograph import numbered

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'monograph-d'

# the design's own short labels (everything else is C or K)
LABELS = {
    'record': 'Publication record',
    'record_hint': 'Point at a square, tap or drag along the record, or use the arrow keys.',
    'record_hint_pubs': 'Lit squares match the search and filters. Tap a year to go to it.',
    'kinds': {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'},
    'older': 'Older paper', 'newer': 'Newer paper',
    'empty': 'No paper matches the search and filters.', 'clear': 'Clear the filters',
}

AR = '<svg class="ar" viewBox="0 0 14 14" aria-hidden="true"><path d="M1.5 7h10M7.5 3l4 4-4 4"/></svg>'
AR_L = '<svg class="ar" viewBox="0 0 14 14" aria-hidden="true"><path d="M12.5 7h-10M6.5 3l-4 4 4 4"/></svg>'
AR_NE = '<svg class="ar" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 11l7.5-7.5M4.5 3h6.5v6.5"/></svg>'
AR_DN = '<svg class="ar" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 1.5v10M3 7.5l4 4 4-4"/></svg>'

# dark-scheme tokens, written once and emitted under both the system-dark and the forced-dark selector
DARK = ('color-scheme: dark; --paper: #0f1013; --ink: #f0eee8; --ink-2: #d4d2cc; --muted: #a4a4ae; --rule: #f0eee8; '
        '--hair: #2d2e35; --line: #7b7b86; --acc: #7d93ff; --acc-2: #a9b6ff; --field: #1c32d4; --field-2: #1529b8; '
        '--on-field: #ffffff; --on-field-2: #d9dfff; --sel: #26307a; --focus: #a9b6ff; --tint: #17181d; '
        '--chip: #1a1b21; --shade: rgba(0, 0, 0, .35); --plate-ring: 1px;')


def ver(out, name):
    return f'{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def shell(C, ctx, out, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    mode = ''.join(f'<button type="button" data-mode="{m}" aria-pressed="{"true" if m == "auto" else "false"}">{t}</button>'
                   for m, t in (('auto', 'Auto'), ('light', 'Light'), ('dark', 'Dark')))
    return f'''<!doctype html>
<html lang="en" data-v="{ctx.key}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<meta name="color-scheme" content="light dark">
{K.HEAD_JS}
<link rel="preload" href="fonts/md-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/md-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(out, 'home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html"><span>A.</span> <span>Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
<div class="mode" role="group" aria-label="Colour theme">{mode}</div>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="wrap">
<p>Set in Archivo and Source Serif 4. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
<script>
(function(){{var r=document.documentElement,bs=[].slice.call(document.querySelectorAll('.mode button'));
function cur(){{var a=r.getAttribute('data-theme');return a==='light'||a==='dark'?a:'auto'}}
function show(){{var c=cur();bs.forEach(function(b){{b.setAttribute('aria-pressed',b.getAttribute('data-mode')===c?'true':'false')}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{var m=b.getAttribute('data-mode');
if(m==='auto'){{r.removeAttribute('data-theme');try{{localStorage.removeItem('home-theme')}}catch(e){{}}}}
else{{r.setAttribute('data-theme',m);try{{localStorage.setItem('home-theme',m)}}catch(e){{}}}}show()}})}});show();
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


def parts(C, p):
    """(authors html, title html, venue text) of an entry; the title is linked when the paper has a link."""
    s = K.split(p['text'])
    if not s:
        return None
    a, t, v = s
    return C.mark_self(a.strip()), C.title_html(p, t.strip()), K.venue_clean(v)[1].strip()


def title_text(p):
    s = K.split(p['text'])
    return s[1].strip() if s else p['text']


def get_link(C, p, title):
    """The paper's DOI or PDF as a fixed, visible target beside the entry (the title links to the same place)."""
    u = p.get('url')
    if not u:
        return '<span class="get none" aria-hidden="true"></span>'
    pdf = u.endswith('.pdf')
    lab = 'PDF' if pdf else 'DOI'
    return (f'<a class="get" href="{C.esc(u)}" tabindex="-1" aria-hidden="true">{lab}{AR_DN if pdf else AR_NE}</a>')


def tags(p):
    t = f'<span class="tag k-{p["kind"]}">{LABELS["kinds"][p["kind"]]}</span>'
    return t + ('<span class="tag">In Russian</span>' if p['ru'] else '')


def entry(C, n, p, year_attr=True):
    """One paper, title first: number, title, authors (own name marked), venue, kind; the DOI/PDF at the right."""
    pr = parts(C, p)
    body = (f'<p class="ti">{pr[1]}</p><p class="au">{pr[0]}</p><p class="ve">{C.esc(pr[2])} {tags(p)}</p>' if pr
            else f'<p class="ve">{C.pub_html(p)} {tags(p)}</p>')
    ya = f' data-year="{p["year"]}"' if year_attr else ''
    return (f'<li id="p{n}" data-n="{n}" data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"{ya}>'
            f'<span class="no">{n}</span><div class="bib">{body}</div>{get_link(C, p, pr[1] if pr else "")}</li>')


def strip(C, nums, interactive):
    """The record: one column per year, one square per paper, stacked oldest at the bottom."""
    years = [p['year'] for _, p in nums if p['year']]
    lo, hi = min(years), max(years)
    cols = []
    for y in range(lo, hi + 1):
        items = sorted(((n, p) for n, p in nums if p['year'] == y), key=lambda x: x[0])
        cells = ''.join(f'<i class="cell k-{p["kind"]}" data-n="{n}"></i>' for n, p in items)
        # labels kept on a phone: the ends and every fifth year, but none within two years of an end (25 beside 26)
        maj = ' maj' if y in (lo, hi) or (y % 5 == 0 and y - lo > 2 and hi - y > 2) else ''
        lab = f'<span class="yl"{"" if interactive else " aria-hidden=\"true\""}>{str(y)[2:]}</span>'
        if not interactive and items:   # the publications page: a year label is also a link to that year
            k = len(items)
            lab += f'<a class="yl ya" href="#y{y}" tabindex="-1" aria-label="{y}: {k} paper{"s" if k > 1 else ""}">{str(y)[2:]}</a>'
        cols.append(f'<div class="col{maj}{"" if items else " zero"}" data-y="{y}"><span class="cells" aria-hidden="true">{cells}</span>'
                    f'{lab}</div>')
    newest = nums[0][0]
    if interactive:
        first = nums[0][1]
        vt = f'{newest}, {first["year"]}: {title_text(first)}'
        attrs = (f' id="strip" role="slider" tabindex="0" aria-label="{LABELS["record"]}: choose a paper" '
                 f'aria-valuemin="1" aria-valuemax="{len(nums)}" aria-valuenow="{newest}" aria-valuetext="{C.esc(vt)}"')
    else:
        return f'<nav class="strip" id="strip" aria-label="Years"><div class="cols">{"".join(cols)}</div></nav>'
    return f'<div class="strip"{attrs}><div class="cols">{"".join(cols)}</div></div>'


def legend(C):
    c = K.counts(C)
    return ('<ul class="legend">' + ''.join(f'<li><i class="cell k-{k}" aria-hidden="true"></i>{LABELS["kinds"][k]} '
                                              f'<span class="num">{c[k]}</span></li>' for k in ('journal', 'conference', 'preprint'))
            + '</ul>')


def record_home(C, nums):
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    cards = []
    for n, p in nums:
        pr = parts(C, p)
        meta = f'<span class="rc-no">{n}</span><span>{p["year"]}</span><span>{LABELS["kinds"][p["kind"]]}</span>' + \
               ('<span>In Russian</span>' if p['ru'] else '')
        if pr:
            body = f'<p class="rc-t">{pr[1]}</p><p class="rc-a">{pr[0]}</p><p class="rc-v">{C.esc(pr[2])}</p>'
        else:
            body = f'<p class="rc-v">{C.pub_html(p)}</p>'
        cards.append(f'<li data-n="{n}"{" class=\"on\"" if n == nums[0][0] else ""}><p class="rc-m">{meta}</p>{body}</li>')
    return f'''<section class="record" aria-labelledby="rec-h">
<div class="wrap rec-grid">
<div class="rec-head">
<h2 id="rec-h">{LABELS['record']}</h2>
<p class="rec-n"><span class="big">{len(C.PUBS)}</span><span class="rec-span">papers, {span[0]}–{span[-1]}</span></p>
{legend(C)}
</div>
<div class="rec-plot">
{strip(C, nums, True)}
<div class="rec-foot"><p class="hint">{LABELS['record_hint']}</p>
<a class="all" href="publications.html">All {len(C.PUBS)} publications{AR}</a></div>
</div>
<div class="rec-card">
<div class="rec-nav"><button type="button" id="older" aria-label="{LABELS['older']}" aria-controls="cards">{AR_L}</button><button type="button" id="newer" aria-label="{LABELS['newer']}" aria-controls="cards">{AR}</button></div>
<ol class="cards" id="cards">{''.join(cards)}</ol>
</div>
</div>
</section>'''


def home(C, ctx, out):
    esc = C.esc
    nums = numbered(C)
    mail = next(h for t, h in C.LINKS if t == 'Email')
    links = (C.link('Email', mail, 'btn primary') + C.link('CV (PDF)', K.CV, 'btn')
             + ''.join(C.link(t, h) for t, h in C.LINKS if t not in ('Email', 'CV (PDF)', 'Publications')))
    work = ''.join(
        f'<li><span class="yr">{esc(y)}</span><div><h4>{esc(t)}</h4><p>{esc(d)}</p></div>'
        + (f'<a class="go" href="{u}">{esc(lab)}{AR_NE}</a>' if u else '<span class="go"></span>')
        + '</li>' for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    recent = ''.join(entry(C, n, p, False) for n, p in nums[:5])
    # the short Now list, with the paper given its full item so that it is named
    paper = next(it for it in K.now_items(C) if K.ATC in it[1])
    now = ''.join(f'<li><span class="d">{d}</span><span>{h}</span></li>'
                  for d, h in (paper if K.ATC in h else (d, h) for d, h in K.now_items(C, short=True)))
    diagrams = {'mem': B.capability_diagram, 'gpu': B.warp_diagram, 'nn': B.fusion_diagram}
    courses = K.courses(C)
    plates = ''.join(f'''<a class="plate {key}" href="{u}">
<span class="plate-k">{esc(k)}</span>
<span class="plate-t">{esc(t)}</span>
<span class="plate-p">{esc(b)}</span>
<span class="plate-go">{esc(go)}{AR}</span>
<span class="plate-fig" aria-hidden="true">{diagrams[key](C)}</span>
</a>''' for i, (k, t, b, u, go, key) in enumerate(courses, 1))
    body = f'''
<section class="wrap mast" aria-labelledby="name">
<figure class="portrait"><img src="photo-480.webp" width="480" height="640" alt="Alexey Paznikov"></figure>
<div class="who">
<div class="ident"><h1 id="name"><span>Alexey</span> <span class="sur">Paznikov</span></h1>
<p class="role"><span>Senior Research Fellow</span><span class="sep" aria-hidden="true"> · </span> <span>National University of Singapore</span></p></div>
<p class="lede">I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run
on: performance engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<nav class="links" aria-label="Contact and profiles">{links}</nav>
</div>
<aside class="now" aria-labelledby="now-h">
<h2 id="now-h">Now</h2>
<ul>{now}</ul>
</aside>
</section>

{record_home(C, nums)}

<section class="wrap row" id="research" aria-labelledby="research-h">
{label('01', 'Research', 'research-h')}
<div class="body">
<h3 class="sub first">Selected work</h3>
<ul class="ledger">{work}</ul>
<div class="areas after">
<div><h3>Performance engineering</h3><p>Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.</p></div>
<div><h3>HPC and MPI</h3><p>Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.</p></div>
<div><h3>Multithreading</h3><p>Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.</p></div>
</div>
</div>
</section>

<section class="wrap row" id="teaching" aria-labelledby="teaching-h">
{label('02', 'Teaching', 'teaching-h')}
<div class="plates">
{plates}
</div>
<div class="body">
<p class="courses"><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p class="courses"><b>Supervision.</b> {K.SUPERVISION}</p>
</div>
</section>

<section class="wrap row" id="publications" aria-labelledby="pubs-h">
{label('03', 'Publications', 'pubs-h')}
<div class="body">
<h3 class="sub first">Recent</h3>
<ol class="pubs">{recent}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters{AR}</a></p>
</div>
</section>

<section class="wrap row" id="experience" aria-labelledby="exp-h">
{label('04', 'Experience', 'exp-h')}
<div class="body">
<ul class="ledger cv">{pos}</ul>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</div>
</section>

<section class="wrap row" id="service" aria-labelledby="svc-h">
{label('05', 'Funding and service', 'svc-h')}
<div class="body">
<details open><summary><span class="ct">{len(C.GRANTS)}</span><span class="st">Research grants, as principal investigator</span></summary><ul class="plain">{grants}</ul></details>
<details open><summary><span class="ct">{len(C.COMMITTEES)}</span><span class="st">Program committees and editorial boards</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span class="ct">{len(C.HONORS)}</span><span class="st">Honours and awards</span></summary><ul class="plain">{hon}</ul></details>
</div>
</section>

<section class="wrap row" id="contact" aria-labelledby="ct-h">
{label('06', 'Contact', 'ct-h')}
<div class="body">
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<ul class="contact"><li>{K.contact_links('</li><li>')}</li></ul>
</div>
</section>
'''
    return shell(C, ctx, out, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body, f'<script src="{ver(out, "record.js")}"></script>')


def publications(C, ctx, out):
    nums = numbered(C)
    c = K.counts(C)
    years = []
    for n, p in nums:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n, p))
    groups = ''.join(
        f'<section class="year row" id="y{y}" data-year="{y}" aria-labelledby="yh{y}"><div class="label"><div class="lab">'
        f'<h2 id="yh{y}">{y if y else "undated"}</h2><span class="yc"><span class="m">{len(items)}</span> of {len(items)}</span></div></div>'
        f'<ol class="pubs body">{"".join(entry(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    kinds = ''.join(f'<button type="button" aria-pressed="{"true" if k == "all" else "false"}" data-v="{k}">{t} <span class="num">{c[k]}</span></button>'
                    for k, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="record pubs-head" aria-labelledby="pt">
<div class="wrap ph-grid">
<div class="ph-title">
<h1 id="pt">Publications</h1>
<p class="rec-n"><span class="big">{len(C.PUBS)}</span><span class="rec-span">papers, {span[0]}–{span[-1]}, newest first;<br>numbered from 1 (the oldest) to {len(C.PUBS)} (the newest)</span></p>
</div>
<div class="rec-plot">
{strip(C, nums, False)}
<div class="ph-legend">{legend(C)}<p class="hint">{LABELS['record_hint_pubs']}</p></div>
</div>
</div>
</section>
<div class="filters-band">
<div class="wrap filters" role="search" aria-label="Filter publications">
<label for="q" class="sr-only">Search titles, venues, co-authors, years</label>
<div class="q"><input id="q" type="search" placeholder="Title, co-author, venue or year" autocomplete="off"><kbd aria-hidden="true">/</kbd></div>
<div class="seg" id="kind" role="group" aria-label="Kind">{kinds}</div>
<label class="ck"><input type="checkbox" id="en"> English only <span class="num">{c['en']}</span></label>
<p id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</p>
</div>
</div>
<div class="wrap list">
{groups}
<div class="empty" id="empty" hidden><p>{LABELS['empty']}</p><button type="button" id="clear">{LABELS['clear']}</button></div>
<p class="note">The 2020 online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
</div>
'''
    return shell(C, ctx, out, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with search and filters.',
                 'publications.html', body, f'<script src="{ver(out, "pubs.js")}"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    css = (ASSETS / 'home.css').read_text(encoding='utf-8')
    dark = (f'@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ {DARK} }} }}\n'
            f':root[data-theme="dark"] {{ {DARK} }}')
    assert css.count('/*@dark*/') == 1
    (out / 'home.css').write_text(css.replace('/*@dark*/', dark), encoding='utf-8')
    for n in ('pubs.js', 'record.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx, out), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx, out), encoding='utf-8')

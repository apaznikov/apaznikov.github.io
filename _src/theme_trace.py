"""theme_trace.py: "Trace", the homepage read through a performance-trace viewer.

The first screen is a career trace, 2005-2026, built from content.py and homekit.py: tracks for positions, research
(projects and grants as PI), code, teaching, publications (one instant per paper, stacked per year) and honours. Spans
are coloured by research area through the AREA tables below, which are the only judgement this theme adds to the data.
Every span is a link to its row further down; focus or hover fills the selection panel; three time ranges rescale the
trace. Below it, each list keeps a small time bar on the same 2005-2026 axis.

Assets live in _src/trace/: home.css, trace.js, pubs.js and fonts (Mona Sans and Martian Mono, OFL)."""
import re
import shutil
from pathlib import Path

import homekit as K
import theme_blueprint as BP

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'trace'

T0, T1 = 2005, 2027          # the full axis, in years; spans are half-open [start, end)
NOW = 2026.96                # December 2026, where open spans ("2024–") end
RANGES = [(2005, 2027), (2016, 2027), (2024, 2027)]

AREAS = [('perf', 'Performance engineering'), ('hpc', 'HPC and MPI'), ('mt', 'Multithreading'),
         ('teach', 'Teaching'), ('edu', 'Education'), ('org', 'Institution, or no single area')]
AREA_NAME = dict(AREAS)

# Colour says area only where an item's own text names one. Positions are institutions and stay graphite ('org'), and
# so does anything whose text names no single area. Each table is a reading of the text, kept in one place.
WORK_AREA = {'Faster data-race detection': 'perf', 'LLVM toolchain for Capstone': 'perf',
             'WTC: compiling concurrent queues': 'perf', 'Data layout optimisation in LLVM': 'perf',
             'Collectives for MPI RMA': 'hpc', 'Relaxed distributed data structures': 'hpc',
             'Delegation-based locks': 'mt'}
# (start of the grant's text, area or 'org', a short tag for its funder, as the text names it)
GRANTS = [('Adaptive data layout', 'perf', 'Huawei'), ('Grant 22-21-00686', 'hpc', 'RSF'),
          ('Grant of the Vladimir Potanin', 'teach', 'Potanin'), ('Grant 19-07-00784', 'mt', 'RFBR'),
          ('Project SP-4971', 'org', 'President grant'), ('1) Tools for optimization of communications', 'org', 'St Petersburg'),
          ('Grant 12-07-31016', 'hpc', 'RFBR'), ('Award on Youth Science', 'org', 'U.M.N.I.K.')]
# short forms for a bar too narrow for the full name; the selection panel always shows the full one
SHORT = {'Faster data-race detection': 'Race detection', 'LLVM toolchain for Capstone': 'Capstone LLVM',
         'WTC: compiling concurrent queues': 'WTC', 'Data layout optimisation in LLVM': 'Data layout',
         'Collectives for MPI RMA': 'RMA collectives', 'Relaxed distributed data structures': 'Relaxed structures',
         'Delegation-based locks': 'Delegation locks', 'Compiling neural networks': 'Neural networks',
         'GPU from the inside': 'GPU', 'Memory Safety with Hardware Capabilities': 'Memory safety',
         'M.S. in Computer Science': 'M.S.', 'Ph.D. in Computer Science': 'Ph.D.',
         'Parallel computing, distributed systems, C++': 'Parallel computing',
         'Parallel programming, computer systems and performance engineering': 'Parallel programming',
         'Rzhanov Institute, SB RAS': 'Rzhanov'}

# Education: the one table both the prose under Experience and the trace's first spans come from.
EDU_PLACE = 'Siberian State University of Telecommunications and Information Sciences, Novosibirsk'
EDUCATION = [('2005–2010', 'M.S. in Computer Science', 'edu-ms'), ('2010–2013', 'Ph.D. in Computer Science', 'edu-phd')]

AREA_TEXT = {
    'perf': 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, profiling and instrumentation.',
    'hpc': 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.',
    'mt': 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile memory, OpenMP.'}
TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel Computing '
          'Technologies · Object-oriented Programming (C++).')

ARROW = ('<svg class="arr" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" '
         'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
OUT = ('<svg class="arr" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5" '
       'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MODE = ('<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="7.2" fill="none" '
        'stroke="currentColor" stroke-width="1.6"/><path d="M10 2.8a7.2 7.2 0 0 1 0 14.4z" fill="currentColor"/></svg>')


def years(s):
    """'2016–2024' -> (2016, 2024); '2024–' -> (2024, NOW); '2021' -> (2021, 2022). Raises on anything else."""
    s = s.strip()
    m = re.fullmatch(r'(\d{4})\s*[–-]\s*(\d{4})?', s)
    if m:
        return int(m.group(1)), (int(m.group(2)) if m.group(2) else NOW)
    if re.fullmatch(r'\d{4}', s):
        return int(s), int(s) + 1
    raise ValueError(f'unparsed year range {s!r}')


def grant_years(g):
    m = re.search(r'\((\d{4})\s*[-–,]\s*(\d{4})\)\s*$', g)
    if not m:
        raise ValueError(f'unparsed grant years {g!r}')
    return int(m.group(1)), int(m.group(2))   # half-open like every other range: '2021-2023' is [2021, 2023)


def grant_row(g):
    hit = [(a, tag) for k, a, tag in GRANTS if g.startswith(k)]
    assert len(hit) == 1, g
    return hit[0]


def grant_area(g):
    return grant_row(g)[0]


def grant_label(g):
    t = re.sub(r'^(Grant|Project) [\w.-]+\.\s*', '', g)
    return re.sub(r'\s*\(\d{4}[^)]*\)\s*$', '', t)


def honour_year(h):
    y = re.findall(r'\b(20\d\d)\b', h)
    assert y, h
    return int(y[-1])


def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:40]


def dur(s, e):
    if e == NOW:
        return 'ongoing'
    n = e - s
    return f'{n} yr'


def pack(items):
    """Greedy first-fit lanes over half-open spans, longest first among equal starts."""
    ends = []
    for it in sorted(items, key=lambda x: (x['s'], -(x['e'] - x['s']))):
        for i, end in enumerate(ends):
            if end <= it['s'] + 1e-9:
                ends[i] = it['e']; it['lane'] = i
                break
        else:
            ends.append(it['e']); it['lane'] = len(ends) - 1
    return max(1, len(ends))


# ---------------------------------------------------------------------------------------------------------------- data

def tracks(C):
    pos = []
    for i, (y, r, o, d) in enumerate(C.POSITIONS):
        s, e = years(y)
        pos.append(dict(s=s, e=e, a='org', label=short_org(o), title=r, sub=o, rng=y, desc=d, href=f'#pos-{i}'))
    edu = []
    for y, deg, hid in EDUCATION:
        s, e = years(y)
        edu.append(dict(s=s, e=e, a='edu', label=deg, title=deg, sub=EDU_PLACE, rng=y, desc='', href=f'#{hid}'))
    work = []
    for k, y, t, d, u, lab in C.WORK:
        if k != 'tutorial':
            s, e = years(y)
            work.append(dict(s=s, e=e, a=WORK_AREA[t], label=t, title=t, sub='Research' if k == 'research' else 'Code', rng=y,
                             desc=d, href=f'#w-{slug(t)}'))
    grants = []
    for i, g in enumerate(C.GRANTS):
        s, e = grant_years(g)
        a, tag = grant_row(g)
        grants.append(dict(s=s, e=e, a=a, label=tag, title=grant_label(g), sub='Research grant, as principal investigator',
                           rng=f'{s}–{e}', desc='' if g.startswith(grant_label(g)) else g, href=f'#grant-{i}'))
    teach = []
    for i, (y, r, o, d) in enumerate(C.POSITIONS):
        if 'Professor' in r:
            s, e = years(y)
            first = d.split(';')[0].rstrip('.')
            teach.append(dict(s=s, e=e, a='teach', label=first, title=first, sub=f'{r}, {o}', rng=y, desc=d, href='#taught'))
    for kick, t, b, u, go, key in K.courses(C):
        teach.append(dict(s=2026, e=NOW, a='teach', label=t, title=t, sub=kick, rng='2026', desc=b, href=f'#course-{key}', course=key))
    out = [('pos', 'Positions', '#experience', pos), ('edu', 'Education', '#education', edu), ('work', 'Work', '#work', work),
           ('grant', 'Grants', '#grants', grants), ('teach', 'Teaching', '#teaching', teach)]
    for _, _, _, items in out:
        for it in items:
            assert T0 <= it['s'] < it['e'] <= T1, it
            it['short'] = SHORT.get(it['label'], '')
    return out


def short_org(o):
    return {'National University of Singapore': 'NUS', 'Saint Petersburg Electrotechnical University “LETI”': 'LETI',
            'Rzhanov Institute of Semiconductor Physics SB RAS': 'Rzhanov Institute, SB RAS',
            'Siberian State University of Telecommunications and Information Sciences': 'SibSUTIS'}.get(o, o)


def x(v):
    return f'{v:g}'


def slice_html(C, track, it):
    esc = C.esc
    a = it['a']
    aria = f'{it["title"]}, {it["sub"]}, {it["rng"]}'
    data = (f' data-k="{esc(track)}" data-t="{esc(it["title"])}" data-o="{esc(it["sub"])}" data-r="{esc(it["rng"])}"'
            f' data-u="{dur(it["s"], it["e"])}" data-a="{a}" data-d="{esc(it["desc"])}"')
    lab = it['label']
    cur = ' data-default="1"' if it.get('href') == '#pos-0' else ''
    return (f'<a class="sl a-{a}" href="{it["href"]}" style="--s:{x(it["s"])};--e:{x(it["e"])};--ln:{it["lane"]}"'
            f' aria-label="{esc(aria)}"{data}{cur}' + (f' data-sl="{esc(it["short"])}"' if it.get('short') else '')
            + f'><span>{esc(lab)}</span></a>')


def pub_years(C):
    by = {}
    for p in C.PUBS:
        by.setdefault(p['year'], []).append(p)
    return dict(sorted(by.items()))


KIND_ORDER = {'journal': 0, 'conference': 1, 'preprint': 2}


def pubs_track(C, link_base='publications.html'):
    esc = C.esc
    cols = []
    for y, ps in pub_years(C).items():
        if not y:
            continue
        ps = sorted(ps, key=lambda p: KIND_ORDER[p['kind']])
        nj = sum(p['kind'] == 'journal' for p in ps); nc = sum(p['kind'] == 'conference' for p in ps)
        npre = sum(p['kind'] == 'preprint' for p in ps)
        parts = [f'{n} {k}' for n, k in ((nj, 'journal'), (nc, 'conference'), (npre, 'preprint')) if n]
        n = len(ps)
        label = f'{y}: {n} publication{"s" if n > 1 else ""} ({", ".join(parts)})'
        titles = ' · '.join((p['title'] or (K.split(p['text']) or ('', p['text'][:90], ''))[1]).strip() for p in ps)
        marks = ''.join(f'<i class="pm k-{p["kind"]}"></i>' for p in ps)
        cols.append(f'<a class="pi" href="{link_base}#y{y}" style="--y:{y}" aria-label="{esc(label)}" data-k="Publications" '
                    f'data-t="{n} publication{"s" if n > 1 else ""} in {y}" data-o="{esc(", ".join(parts))}" data-r="{y}" '
                    f'data-u="" data-a="pub" data-d="{esc(titles)}">{marks}</a>')
    return ''.join(cols)


def honours_track(C):
    esc = C.esc
    seen = {}
    out = []
    for h in C.HONORS:
        y = honour_year(h)
        k = seen.get(y, 0); seen[y] = k + 1
        title = h.rsplit(',', 1)[0] if re.search(r',\s*\d{4}', h) else h
        out.append(f'<a class="hi" href="#honours" style="--y:{y};--st:{k}" aria-label="{esc(h)}" data-k="Honours" '
                   f'data-t="{esc(title)}" data-o="Honours and awards" data-r="{y}" data-u="" data-a="hon" data-d=""></a>')
    return ''.join(out), max(seen.values())


def ruler():
    ticks = []
    for y in range(T0, T1 + 1):
        cls = 'tk' + (' t5' if y % 5 == 0 else '') + (' near' if y == int(NOW) - 1 else '')
        ticks.append(f'<span class="{cls}" style="--y:{y}"><b>{y}</b></span>')
    return ''.join(ticks)


def trace(C):
    rows = []
    for key, name, href, items in tracks(C):
        n = pack(items)
        if key == 'teach':
            for k, it in enumerate(i for i in items if i.get('course')):
                it['lane'] = k + 1
            n = 1 + sum(1 for i in items if i.get('course'))
        sl = ''.join(slice_html(C, name, it) for it in sorted(items, key=lambda i: (i['lane'], i['s'])))
        rows.append(f'<div class="trk t-{key}"><a class="th" href="{href}"><span>{name}</span><small>{len(items)}</small></a>'
                    f'<div class="lanes" style="--n:{n}">{sl}</div></div>')
    pubs = pubs_track(C)
    hon, hn = honours_track(C)
    rows.append(f'<div class="trk t-pub"><a class="th" href="publications.html"><span>Publications</span><small>{len(C.PUBS)}</small></a>'
                f'<div class="lanes inst">{pubs}</div></div>')
    rows.append(f'<div class="trk t-hon"><a class="th" href="#honours"><span>Honours</span><small>{len(C.HONORS)}</small></a>'
                f'<div class="lanes inst" style="--n:{hn}">{hon}</div></div>')
    legend = ''.join(f'<li><i class="sw a-{k}"></i>{v}</li>' for k, v in AREAS)
    zoom = ''.join(f'<button type="button" data-r0="{a}" data-r1="{b}" aria-pressed="{"true" if i == 0 else "false"}">'
                   f'{a}–{b - 1}</button>' for i, (a, b) in enumerate(RANGES))
    return f'''<figure class="trace" id="trace" aria-labelledby="trace-cap">
<div class="trace-bar">
<figcaption id="trace-cap"><b>Career trace, 2005–2026.</b> Bars are spans of work, coloured by area; squares are papers.<span class="kbd-hint"> Hover or focus
for details, select to jump to it.</span></figcaption>
<div class="zoom" role="group" aria-label="Time range">{zoom}</div>
</div>
<ul class="legend" aria-label="Areas">{legend}<li class="pk"><i class="pm k-journal"></i>journal</li><li class="pk"><i class="pm k-conference"></i>conference</li><li class="pk"><i class="pm k-preprint"></i>preprint</li><li class="hint kbd-hint">Arrow keys move along and between tracks</li></ul>
<div class="tview" id="tview">
<div class="tgrid" id="tgrid" style="--r0:{T0};--r1:{T1};--now:{NOW}" role="group" aria-label="Career trace">
<div class="rul"><div class="th"></div><div class="ticks" aria-hidden="true">{ruler()}<span class="nowtk" style="--y:{NOW}"><b>Dec 2026</b></span></div></div>
{''.join(rows)}
<div class="vgrid" aria-hidden="true">{''.join(f'<i class="{"g5" if y % 5 == 0 else ""}" style="--y:{y}"></i>' for y in range(T0, T1 + 1))}<i class="gnow" style="--y:{NOW}"></i></div>
</div>
</div>
<div class="sel" id="sel" aria-hidden="true">
<div class="sel-k"><i class="sw" id="sel-sw"></i><span id="sel-k"></span><span id="sel-a"></span></div>
<div class="sel-main"><p class="sel-t"><b id="sel-t"></b> <span id="sel-o"></span></p><p class="sel-d" id="sel-d"></p></div>
<div class="sel-r"><span id="sel-r"></span><span id="sel-u"></span></div>
</div>
</figure>'''


# ------------------------------------------------------------------------------------------------------------- the page

def mini(s, e, a):
    """A time bar on the shared 2005-2026 axis, beside a list row."""
    return (f'<span class="mini" aria-hidden="true"><i class="a-{a}" style="--s:{x(s)};--e:{x(e)}"></i></span>')


def head(n, title, hid, meta='', mm=''):
    return (f'<div class="sh"><span class="sh-n">{n}</span><h2 id="{hid}">{title}</h2>'
            + (f'<span class="sh-m">{meta}</span>' if meta else '') + mm
            + ('<span class="mr" aria-hidden="true"><b>2005</b><b>2015</b><b>2026</b></span>' if mm else '') + '</div>')


def minimap(items):
    """The section's own track from the trace, small, on the fixed 2005-2026 axis, beside its heading."""
    items = [dict(it) for it in items]
    n = pack(items)
    bars = ''.join(f'<i class="a-{it["a"]}" style="--s:{x(it["s"])};--e:{x(it["e"])};--ln:{it["lane"]}"></i>' for it in items)
    s = min(it['s'] for it in items); e = max(it['e'] for it in items)
    rng = f'{s}–{2026 if e == NOW else int(e) - 1}'
    return rng, f'<span class="mm" style="--n:{n}" aria-hidden="true">{bars}</span>'


def pub_minimap(C):
    by = pub_years(C)
    top = max(len(v) for v in by.values())
    bars = ''.join(f'<i style="--y:{y};--h:{len(v) / top:.3f}"></i>' for y, v in by.items() if y)
    return f'<span class="mm mm-p" aria-hidden="true">{bars}</span>'


def section_maps(C):
    tr = {key: items for key, _, _, items in tracks(C)}
    return {'research': minimap(tr['work']), 'teach': minimap(tr['teach']), 'exp': minimap(tr['pos'] + tr['edu']),
            'svc': minimap(tr['grant'])}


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
<link rel="preload" href="fonts/mona-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html"><i class="brand-mk" aria-hidden="true"><b></b><b></b><b></b></i><span>Alexey Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
<button class="mode" type="button" id="theme" aria-label="Switch light or dark theme">{MODE}</button>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>Set in Mona Sans and Martian Mono. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{K.TOGGLE_JS}
{K.MAIL_JS}
{extra_js}
</body>
</html>
'''


def home(C, ctx):
    esc = C.esc
    links = ''.join(K.link(t, h, 'chip') for t, h in C.LINKS)
    now_mark = {0: 'teach', 1: 'teach', 2: 'teach', 3: 'pub', 4: 'org'}
    now = ''.join(f'<li><time>{d}</time><i class="nm {"pm k-conference" if now_mark[i] == "pub" else "a-" + now_mark[i]}" aria-hidden="true"></i>'
                  f'<span>{h}</span></li>' for i, (d, h) in enumerate(K.now_items(C)))
    areas = ''.join(f'<div class="area a-{k}"><h3><i class="sw a-{k}" aria-hidden="true"></i>{AREA_NAME[k]}</h3><p>{AREA_TEXT[k]}</p></div>'
                    for k in ('perf', 'hpc', 'mt'))
    work = ''
    for k, y, t, d, u, lab in C.WORK:
        if k == 'tutorial':
            continue
        s, e = years(y)
        go = (f'<a class="go" href="{u}">{esc(lab)}{OUT}</a>' if u else '')
        work += (f'<li id="w-{slug(t)}" class="row"><div class="when"><span class="yr">{esc(y)}</span>{mini(s, e, WORK_AREA[t])}</div>'
                 f'<div class="what"><h3>{esc(t)}</h3><p>{esc(d)}</p>{go}</div>'
                 f'<span class="tag a-{WORK_AREA[t]}">{"research" if k == "research" else "code"}</span></li>')
    cards = ''
    figs = {'mem': BP.capability_diagram(C), 'gpu': BP.warp_diagram(C), 'nn': BP.fusion_diagram(C)}
    for kick, t, b, u, go, key in K.courses(C):
        cards += f'''<article class="course c-{key}" id="course-{key}">
<a class="course-a" href="{u}"><div class="course-fig">{figs[key]}</div>
<div class="course-txt"><span class="kick">{esc(kick)}</span><h3>{esc(t)}</h3><p>{esc(b)}</p>
<span class="cta">{esc(go)}{ARROW}</span></div></a></article>'''
    posts = ''
    for i, (y, r, o, d) in enumerate(C.POSITIONS):
        if 'Professor' in r:
            s, e = years(y)
            posts += (f'<li class="row"><div class="when"><span class="yr">{y}</span>{mini(s, e, "org")}</div>'
                      f'<div class="what"><h3>{esc(r)}</h3><p>{esc(o)}</p></div></li>')
    recent = sorted(C.PUBS, key=lambda p: -p['year'])[:5]
    sel = ''.join(f'<li><span class="yr">{p["year"]}</span><i class="pm k-{p["kind"]}" aria-hidden="true"></i>'
                  f'<span class="cit">{C.pub_html(p)}</span></li>' for p in recent)
    pos = ''
    for i, (y, r, o, d) in enumerate(C.POSITIONS):
        s, e = years(y)
        pos += (f'<li id="pos-{i}" class="row"><div class="when"><span class="yr">{esc(y)}</span>{mini(s, e, 'org')}</div>'
                f'<div class="what"><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>')
    edu_rows = ''.join(f'<li id="{hid}" class="row"><div class="when"><span class="yr">{y}</span>{mini(*years(y), "edu")}</div>'
                       f'<div class="what"><h3>{deg}</h3><p class="org">{EDU_PLACE}</p></div></li>' for y, deg, hid in EDUCATION)
    grants = ''
    for i, g in enumerate(C.GRANTS):
        s, e = grant_years(g)
        grants += (f'<li id="grant-{i}" class="row"><div class="when"><span class="yr">{s}–{e}</span>{mini(s, e, grant_area(g))}</div>'
                   f'<div class="what"><p>{esc(g)}</p></div></li>')
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li><span class="yr">{honour_year(h)}</span><i class="hm" aria-hidden="true"></i><span>{esc(h)}</span></li>'
                  for h in C.HONORS)
    span = (T0, 2026)
    maps = section_maps(C)
    body = f'''
<section class="hero" aria-labelledby="name">
<div class="wrap hero-top">
<figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<div class="ident">
<p class="kicker">Senior Research Fellow · National University of Singapore</p>
<h1 id="name">Alexey Paznikov</h1>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
</div>
<div class="wrap hero-trace">{trace(C)}</div>
</section>

<section class="wrap sec" id="now" aria-labelledby="now-h">
{head('00', 'Now', 'now-h')}
<ol class="log">{now}</ol>
</section>

<section class="wrap sec" id="research" aria-labelledby="research-h">
{head('01', 'Research', 'research-h', *maps['research'])}
<div class="areas">{areas}</div>
<h3 class="sub" id="work">Selected work</h3>
<div class="axis-head" aria-hidden="true"><span>{span[0]}</span><span>{span[1]}</span></div>
<ul class="rows">{work}</ul>
</section>

<section class="sec teach-sec" id="teaching" aria-labelledby="teaching-h">
<div class="wrap">
{head('02', 'Teaching', 'teaching-h', *maps['teach'])}
<p class="sec-lede">Three interactive courses, each with its own site and its own look.</p>
<div class="courses">{cards}</div>
<div class="taught" id="taught">
<ul class="rows posts">{posts}</ul>
<dl class="facts"><div><dt>Courses taught</dt><dd>{TAUGHT}</dd></div><div><dt>Supervision</dt><dd>{K.SUPERVISION}</dd></div></dl>
</div>
</div>
</section>

<section class="wrap sec" id="publications" aria-labelledby="pubs-h">
{head('03', 'Publications', 'pubs-h', f'{len(C.PUBS)} papers', pub_minimap(C))}
<ol class="recent">{sel}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>
</section>

<section class="wrap sec" id="experience" aria-labelledby="exp-h">
{head('04', 'Experience', 'exp-h', *maps['exp'])}
<ul class="rows">{pos}</ul>
<h3 class="sub" id="education">Education</h3>
<ul class="rows">{edu_rows}</ul>
<p class="thesis"><a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a></p>
</section>

<section class="wrap sec" id="service" aria-labelledby="svc-h">
{head('05', 'Funding and service', 'svc-h', *maps['svc'])}
<details open id="grants"><summary><span>Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="rows grants">{grants}</ul></details>
<details id="committees"><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details id="honours"><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="hon">{hon}</ul></details>
</section>

<section class="wrap sec" id="contact" aria-labelledby="ct-h">
{head('06', 'Contact', 'ct-h')}
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links()}</p>
</section>
'''
    return shell(C, ctx, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and parallel '
                 'systems; data-race detection.', 'index.html', body, '<script src="trace.js"></script>')


def publications(C, ctx):
    esc = C.esc
    by = pub_years(C)
    groups = ''
    for y in sorted(by, reverse=True):
        ps = by[y]
        items = ''.join(
            f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><i class="pm k-{p["kind"]}" aria-hidden="true"></i>'
            f'<div><span class="cit">{C.pub_html(p)}</span> <span class="tag">{p["kind"]}</span>'
            + (' <span class="tag">in Russian</span>' if p['ru'] else '') + '</div></li>' for p in ps)
        groups += (f'<section class="year" data-year="{y}" id="y{y}" aria-labelledby="yh{y}"><h2 id="yh{y}">{y if y else "undated"}</h2>'
                   f'<ol class="plist">{items}</ol></section>')
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    hist = pubs_track(C, link_base='')
    pos = next(items for key, _, _, items in tracks(C) if key == 'pos')
    npos = pack(pos)
    for it in pos:
        it['href'] = 'index.html' + it['href']
    posl = ''.join(slice_html(C, 'Positions', it) for it in pos)
    ticks = ''.join(f'<span class="tk{" t5" if y % 5 == 0 else ""}" style="--y:{y}"><b>{y}</b></span>' for y in range(T0, T1 + 1))
    c = K.counts(C)
    body = f'''
<section class="wrap pubs-mast" aria-labelledby="pt">
<p class="kicker"><a href="index.html">Alexey Paznikov</a></p>
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first. The 2020
online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
<figure class="hist" aria-labelledby="hist-cap">
<figcaption id="hist-cap">Papers per year: {c['journal']} journal, {c['conference']} conference, {c['preprint']} preprint, under the
positions they were written in. Each column links to its year; the filters below dim what they hide.</figcaption>
<div class="hview"><div class="tgrid hgrid" style="--r0:{T0};--r1:{T1}">
<div class="trk t-pub"><span class="th"><span>Papers</span><small>{len(C.PUBS)}</small></span><div class="lanes inst">{hist}</div></div>
<div class="rul"><div class="th"></div><div class="ticks" aria-hidden="true">{ticks}</div></div>
<div class="trk"><span class="th"><span>Positions</span><small>{len(pos)}</small></span><div class="lanes" style="--n:{npos}">{posl}</div></div>
</div></div>
</figure>
<div class="filters" role="group" aria-label="Filter publications">
<label for="q" class="sr-only">Search</label><input id="q" type="search" placeholder="Search titles, venues, co-authors">
<div class="seg" id="kind"><button type="button" aria-pressed="true" data-v="all">All</button><button type="button" aria-pressed="false" data-v="journal"><i class="pm k-journal" aria-hidden="true"></i>Journal</button><button type="button" aria-pressed="false" data-v="conference"><i class="pm k-conference" aria-hidden="true"></i>Conference</button><button type="button" aria-pressed="false" data-v="preprint"><i class="pm k-preprint" aria-hidden="true"></i>Preprint</button></div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</section>
<div class="wrap pubs-body">
<p class="empty" id="empty" hidden>No publication matches these filters. <button type="button" id="reset">Clear the filters</button></p>
{groups}
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, '<script src="trace.js"></script><script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js', 'trace.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

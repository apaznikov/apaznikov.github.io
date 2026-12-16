"""theme_monograph_c2.py: "Monograph C2", Monograph C finished. The same page -- the blue surname, Archivo over Source
Serif, black rules, the 12-column grid with numbered labels in the margin, the three course plates with their
diagrams -- refined by subtraction: one resolved stylesheet, six static font cuts, sentence-case small labels, a
natural photo, no scroll bar or pulsing dot, a three-state theme control, 44 px targets on phones, title-first
bibliography entries and a Preprint filter with an empty state on the publications page."""
import shutil
import homekit as K
import theme_blueprint as B
from pathlib import Path
from theme_monograph import numbered, label

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'monograph-c2'
# the arrows are drawn, not typed: neither face carries them, and a fallback font would set them in another hand
ARROW = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M1.5 8h12M9 3.5 13.5 8 9 12.5" '
         'fill="none" stroke="currentColor" stroke-width="1.9"/></svg>')
ARROW_NE = ('<svg class="ar" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M3.5 12.5 12 4M5.5 3.5H12.5V10.5" '
            'fill="none" stroke="currentColor" stroke-width="1.9"/></svg>')
KIND = {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'}

THEME_JS = '''<script>
(function(){var r=document.documentElement,bs=[].slice.call(document.querySelectorAll('.theme button'));
function cur(){var a=r.getAttribute('data-theme');return a==='light'||a==='dark'?a:'auto'}
function sync(){var c=cur();bs.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-t')===c?'true':'false')})}
bs.forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-t');
if(t==='auto'){r.removeAttribute('data-theme');try{localStorage.removeItem('home-theme')}catch(e){}}
else{r.setAttribute('data-theme',t);try{localStorage.setItem('home-theme',t)}catch(e){}}sync()})});sync();
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.setAttribute('data-was',d.open?'1':'0');d.open=true})});
addEventListener('afterprint',function(){document.querySelectorAll('details[data-was]').forEach(function(d){d.open=d.getAttribute('data-was')==='1'})});
})();
</script>'''


def shell(C, ctx, title, desc, current, body, extra_js=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#research'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    theme = ''.join(f'<button type="button" data-t="{v}" aria-pressed="false">{t}</button>'
                    for v, t in (('auto', 'Auto'), ('light', 'Light'), ('dark', 'Dark')))
    return f'''<!doctype html>
<html lang="en" data-v="{ctx.key}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
{K.HEAD_JS}
<link rel="preload" href="fonts/mc-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/mc-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html">A. Paznikov</a>
<nav aria-label="Site">{nav}</nav>
<div class="theme" role="group" aria-label="Colour theme">{theme}</div>
</div></header>
<main id="main">
{body}
</main>
<footer class="colophon"><div class="wrap">
<p>Set in Archivo and Source Serif 4. Last updated December 2026.</p>
<p><a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
</div></footer>
{THEME_JS}
{C.MAIL_JS}
{extra_js}
</body>
</html>
'''


def entry(C, n, p, kind=True):
    """One paper, title first: number, title (linked when the paper has a link), authors with the owner's name marked,
    venue, and on the publications page its kind; the DOI or PDF named as a visible target."""
    s = K.split(p['text'])
    if s:
        a, t, v = s
        venue = C.esc(K.venue_clean(v)[1].strip())
        body = f'<p class="ti">{C.title_html(p, t.strip())}</p><p class="au">{C.mark_self(a.strip())}</p>'
    else:   # every current entry splits; an unrecognised shape falls back to the full citation
        venue, body = '', f'<p class="ti">{C.pub_html(p)}</p>'
    meta = []
    if kind:
        meta.append(KIND.get(p['kind'], p['kind']))
        if p['ru'] and 'in russian' not in p['text'].lower():
            meta.append('in Russian')
    u = p.get('url')
    get = (f'<a class="get" href="{C.esc(u)}" tabindex="-1" aria-hidden="true">{"PDF" if u.endswith(".pdf") else "DOI"}</a>'
           if u else '')
    m = f'<span class="k">{" · ".join(meta)}</span>' if meta else ''
    line = f'<p class="m">{m}{get}</p>' if m or get else ''
    return (f'<li data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"><span class="no">[{n}]</span>'
            f'<div class="e">{body}<p class="ve">{venue}</p>{line}</div></li>')


def home(C, ctx):
    esc = C.esc
    links = ''.join(C.link(t, h) for t, h in C.LINKS)
    work = ''.join(
        f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
        + (f'<a class="go" href="{u}" aria-label="{esc(t)}: {esc(lab)}">{esc(lab)}{ARROW_NE}</a>' if u else '')
        + '</li>' for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    recent = ''.join(entry(C, n, p, kind=False) for n, p in numbered(C)[:5])
    now = ''.join(f'<dt>{d}</dt><dd>{h}</dd>' for d, h in K.now_items(C))
    diagrams = {'mem': B.capability_diagram, 'gpu': B.warp_diagram, 'nn': B.fusion_diagram}
    plates = ''.join(f'''<a class="plate {key}" href="{u}">
<span class="plate-k">{esc(k)}</span>
<span class="plate-t">{esc(t)}</span>
<span class="plate-p">{esc(b)}</span>
<span class="plate-go">{esc(go)}<span>{ARROW}</span></span>
<span class="plate-fig" aria-hidden="true">{diagrams[key](C)}</span>
</a>''' for k, t, b, u, go, key in K.courses(C))
    contact = ''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in K.CONTACT)
    body = f'''
<section class="wrap mast" aria-labelledby="name">
<div class="intro">
<figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<div class="who">
<div class="ident"><h1 id="name"><span>Alexey</span> <span>Paznikov</span></h1>
<p class="role">Senior Research Fellow<br>National University of Singapore</p></div>
<p class="lede">I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run
on: performance engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<nav class="links" aria-label="Profiles">{links}</nav>
</div>
<aside class="now" aria-labelledby="now-h">
<h2 id="now-h">Now</h2>
<dl>
{now}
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
{plates}
<p class="courses"><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance Engineering (Compiler
Optimisation) · Parallel Computing Technologies · Object-oriented Programming (C++).</p>
<p class="courses"><b>Supervision.</b> {K.SUPERVISION}</p>
</div>
</section>

<section class="wrap row" aria-labelledby="pubs-h">
{label('03', 'Publications', 'pubs-h')}
<div class="body">
<ol class="biblio">{recent}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters{ARROW}</a></p>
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
<details open><summary><span>Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>
</div>
</section>

<section class="wrap row" id="contact" aria-labelledby="ct-h">
{label('06', 'Contact', 'ct-h')}
<div class="body">
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<ul class="contact">{contact}</ul>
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
        f'<section class="year row" data-year="{y}" aria-label="{y if y else "Undated"}"><div class="label"><div class="lab">'
        f'<h2>{y if y else "Undated"}</h2></div></div>'
        f'<ol class="biblio body">{"".join(entry(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    kinds = ''.join(f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-v="{v}">{t}</button>'
                    for v, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="wrap pubs-mast" aria-labelledby="pt">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span[0]}–{span[-1]}, newest first; numbered
from 1 (the oldest) to {len(C.PUBS)} (the newest). The 2020 online-first entry of the Journal of Supercomputing paper is
folded into its 2021 volume.</p>
<div class="filters" role="search" aria-label="Filter publications">
<label for="q" class="sr-only">Search publications</label><input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off">
<div class="seg" id="kind" role="group" aria-label="Kind">{kinds}</div>
<label class="ck"><input type="checkbox" id="en"> English only</label>
<span id="count" aria-live="polite"></span>
</div>
</section>
<div class="wrap">{groups}
<p class="none" id="none" hidden>No publication matches. <button type="button" id="reset">Clear the search and filters</button></p>
</div>
'''
    return shell(C, ctx, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with filters.', 'publications.html',
                 body, '<script src="pubs.js"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    if out.resolve() != HERE.parent.resolve():  # the site root already holds the photo
        shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx), encoding='utf-8')

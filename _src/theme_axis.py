"""theme_axis.py: "Axis". The whole page hangs on one vertical axis down the middle. Everything that says
when, where or what kind (section names, dates, venues, counts, the first name) is set flush right against the axis in
the second ink, cinnabar; everything you read (the surname, the statement, titles, descriptions) starts flush left
from it in the first ink, a Prussian blue-black. One grotesque (Schibsted Grotesk, three static weights), no rules,
no boxes, no pictures but the portrait: the alignment draws the line.

Text comes from content.py (C) and homekit.py (K). The research areas, the lede's first sentence, the courses taught
and the education line are the live page's (theme_monograph.py) words, repeated verbatim; the short labels of this
design are in LABELS below."""
import hashlib
import shutil
from pathlib import Path

import homekit as K
from theme_monograph import numbered

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'axis'

LABELS = {
    'kinds': {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'},
    'empty': 'No paper matches the search and filters.', 'clear': 'Clear the filters',
    'search': 'Search', 'kind': 'Kind', 'lang': 'Language', 'en': 'English only', 'shown': 'Shown',
    'profiles': 'Profiles', 'email': 'Email', 'cv': 'CV', 'theme': 'Theme',
}

# the live page's words (theme_monograph.py), kept identical
AREAS = [('Performance engineering', 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and '
          'Clang transformations, profiling and instrumentation.'),
         ('HPC and MPI', 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed '
          'data structures.'),
         ('Multithreading', 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and '
          'non-volatile memory, OpenMP.')]
LEDE_HEAD = ('I work on making parallel programs <em>fast</em> and <em>correct</em> on the machines they actually run on: '
             'performance engineering, compilers, MPI and multithreading.')
TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel Computing '
          'Technologies · Object-oriented Programming (C++).')
EDU = ('Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010), Siberian State University of '
       'Telecommunications and Information Sciences, Novosibirsk.')

NE = '<span class="ar" aria-hidden="true">↗</span>'
RA = '<span class="ar" aria-hidden="true">→</span>'


def ver(out, name):
    return f'{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def row(meta, body, cls='', tag='div', attrs=''):
    """One line of the axis: what/when/where flush right in the left cell, the text flush left in the right cell."""
    c = f' class="r{" " + cls if cls else ""}"'
    return f'<{tag}{c}{attrs}><div class="m">{meta}</div><div class="c">{body}</div></{tag}>'


def head_row(title, hid, tag='h2'):
    return f'<div class="r hd"><{tag} class="m" id="{hid}">{title}</{tag}></div>'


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
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('home-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/axis-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(out, 'home.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top">
<div class="r bar">
<div class="m"><a class="brand" href="index.html"><span>Alexey</span> Paznikov</a></div>
<div class="c"><nav aria-label="Site">{nav}</nav>
<div class="mode" role="group" aria-label="{LABELS['theme']}">{mode}</div></div>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="r">
<div class="m"><p>Set in Schibsted Grotesk.</p></div>
<div class="c"><p>Last updated December 2026. <a href="https://github.com/apaznikov">github.com/apaznikov</a></p></div>
</div>
</footer>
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


def pub_row(C, n, p, home=False):
    """A paper on the axis: number, kind and its link at the left; title, authors and venue at the right."""
    esc = C.esc
    parts = K.split(p['text'])
    if parts:
        authors, title, venue = parts
        sep, venue = K.venue_clean(venue)
        title = title.strip().rstrip('.')
        t = f'<a href="{esc(p["url"])}">{esc(title)}</a>' if p.get('url') else esc(title)
        text = (f'<p class="ti">{t}</p><p class="au">{C.mark_self(authors.strip())}</p>'
                f'<p class="ve">{esc(venue.strip())}</p>')
    else:
        text = f'<p class="au">{C.pub_html(p)}</p>'
    kind = LABELS['kinds'][p['kind']]
    meta = [f'<span class="no">[{n}]</span>']
    if home:
        meta.append(f'<span>{p["year"]}</span>')
    meta.append(f'<span>{kind}</span>')
    if p['ru']:
        meta.append('<span>in Russian</span>')
    if p.get('url'):
        lab = 'PDF' if p['url'].endswith('.pdf') else 'DOI'
        meta.append(f'<a class="get" href="{esc(p["url"])}" aria-label="{lab}: {esc(parts[1].strip().rstrip(".") if parts else str(n))}">'
                    f'{lab}{NE}</a>')
    attrs = '' if home else f' data-kind="{p["kind"]}" data-ru="{int(p["ru"])}"'
    return row(''.join(meta), text, 'pub', 'li', attrs)


def home(C, ctx, out):
    esc = C.esc
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS)
    now = ''.join(row(f'<span class="d">{d}</span>', f'<p>{h}</p>', 'now', 'li') for d, h in K.now_items(C))
    areas = ''.join(row(f'<h3>{esc(t)}</h3>', f'<p>{esc(d)}</p>', 'area', 'li') for t, d in AREAS)
    work = ''.join(row(f'<span class="d">{esc(y)}</span>',
                       f'<h4>{esc(t)}</h4><p>{esc(d)}</p>'
                       + (f'<p class="go"><a href="{u}">{esc(lab)}{NE}</a></p>' if u else ''), 'work', 'li')
                   for k, y, t, d, u, lab in C.WORK if k != 'tutorial')
    courses = ''.join(row(f'<span class="d">{esc(k)}</span>',
                          f'<h3 class="ct"><a href="{u}">{esc(t)}</a></h3><p>{esc(b)}</p>'
                          f'<p class="go"><a href="{u}" aria-label="{esc(go)}: {esc(t)}">{esc(go)}{RA}</a></p>', 'course', 'li')
                      for k, t, b, u, go, key in K.courses(C))
    pos = ''.join(row(f'<span class="d">{esc(y)}</span>',
                      f'<h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p>', 'pos', 'li')
                  for y, r, o, d in C.POSITIONS)
    recent = ''.join(pub_row(C, n, p, home=True) for n, p in numbered(C)[:5])

    def svc(title, items, open_=False):
        lis = ''.join(f'<li>{esc(x)}</li>' for x in items)
        return row(f'<span class="cnt">{len(items)}</span>',
                   f'<details{" open" if open_ else ""}><summary>{title}</summary><ul class="plain">{lis}</ul></details>', 'svc')
    body = f'''
<section class="mast" aria-labelledby="name">
<h1 class="r name" id="name"><span class="m">Alexey</span> <span class="c">Paznikov</span></h1>
<div class="r intro">
<div class="m"><figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure></div>
<div class="c">
<p class="role">Senior Research Fellow, National University of Singapore</p>
<p class="lede">{LEDE_HEAD} {K.LEDE_TAIL}</p>
<ul class="links" aria-label="Profiles">{links}</ul>
</div>
</div>
</section>

<section class="sec" aria-labelledby="now-h">
{head_row('Now', 'now-h')}
<ol class="rows">{now}</ol>
</section>

<section class="sec" id="research" aria-labelledby="research-h">
{head_row('Research', 'research-h')}
<ul class="rows">{areas}</ul>
{head_row('Selected work', 'work-h', 'h3')}
<ul class="rows">{work}</ul>
</section>

<section class="sec" id="teaching" aria-labelledby="teaching-h">
{head_row('Teaching', 'teaching-h')}
<ul class="rows">{courses}</ul>
{row('<h3>Courses taught</h3>', f'<p>{TAUGHT}</p>', 'area')}
{row('<h3>Supervision</h3>', f'<p>{K.SUPERVISION}</p>', 'area')}
</section>

<section class="sec" aria-labelledby="pubs-h">
{head_row('Publications', 'pubs-h')}
<ol class="rows">{recent}</ol>
{row('', f'<p class="more"><a href="publications.html">All {len(C.PUBS)} publications, with search and filters{RA}</a></p>')}
</section>

<section class="sec" aria-labelledby="exp-h">
{head_row('Experience', 'exp-h')}
<ul class="rows">{pos}</ul>
{row('<h3>Education</h3>', f'<p>{EDU} <a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>', 'area')}
</section>

<section class="sec" aria-labelledby="svc-h">
{head_row('Funding and service', 'svc-h')}
{svc('Research grants, as principal investigator', C.GRANTS, True)}
{svc('Program committees and editorial boards', C.COMMITTEES)}
{svc('Honours and awards', C.HONORS)}
</section>

<section class="sec" id="contact" aria-labelledby="ct-h">
{head_row('Contact', 'ct-h')}
{row(f'<h3>{LABELS["email"]}</h3>', f'<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>', 'area')}
{row(f'<h3>{LABELS["cv"]}</h3>', f'<p class="contact-cv"><a href="{K.CV}">CV (PDF)</a></p>', 'area')}
{row(f'<h3>{LABELS["profiles"]}</h3>', '<ul class="plain prof">' + ''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in K.CONTACT) + '</ul>', 'area')}
</section>
'''
    return shell(C, ctx, out, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and '
                 'parallel systems; data-race detection.', 'index.html', body)


def publications(C, ctx, out):
    nums = numbered(C)
    years = []
    for n, p in nums:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n, p))
    groups = ''.join(
        f'<section class="sec year" data-year="{y}" aria-labelledby="y{y}">{head_row(str(y) if y else "undated", f"y{y}")}'
        f'<ol class="rows">{"".join(pub_row(C, n, p) for n, p in items)}</ol></section>'
        for y, items in years)
    span = sorted(p['year'] for p in C.PUBS if p['year'])
    c = K.counts(C)
    kinds = ''.join(f'<button type="button" aria-pressed="{"true" if k == "all" else "false"}" data-v="{k}">{t} <span class="n">{c[k]}</span></button>'
                    for k, t in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    body = f'''
<section class="mast pubs-mast" aria-labelledby="pt">
<div class="r name"><h1 class="m" id="pt">Publications</h1></div>
{row('<span class="d">' + f'{span[0]}–{span[-1]}' + '</span>',
     f'<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, newest first; numbered from 1 (the oldest) '
     f'to {len(C.PUBS)} (the newest). The 2020 online-first entry of the Journal of Supercomputing paper is folded into its '
     f'2021 volume.</p>', 'intro')}
<div class="filters" role="search" aria-label="Filter publications">
{row(f'<label for="q">{LABELS["search"]}</label>', '<input id="q" type="search" placeholder="Title, venue or co-author" autocomplete="off">', 'f')}
{row(f'<span id="kind-l">{LABELS["kind"]}</span>', f'<div class="seg" id="kind" role="group" aria-labelledby="kind-l">{kinds}</div>', 'f')}
{row(f'<span>{LABELS["lang"]}</span>', f'<label class="ck"><input type="checkbox" id="en"> {LABELS["en"]} <span class="n">{c["en"]}</span></label>', 'f')}
{row(f'<span>{LABELS["shown"]}</span>', f'<p id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</p>', 'f')}
</div>
</section>
<div class="empty" id="empty" hidden>{row('', f'<p>{LABELS["empty"]}</p><button type="button" id="clear">{LABELS["clear"]}</button>')}</div>
<div class="years">{groups}</div>
'''
    return shell(C, ctx, out, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with search and filters.',
                 'publications.html', body, f'<script src="{ver(out, "pubs.js")}"></script>')


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('home.css', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    if out.resolve() != HERE.parent.resolve():  # the site root already holds the photo
        shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx, out), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx, out), encoding='utf-8')

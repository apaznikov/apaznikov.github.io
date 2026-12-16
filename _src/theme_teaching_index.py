"""theme_teaching_index.py: "Teaching (index)", the teaching sub-site in the language of the lab hub's index design.

A typographic contents page: the three interactive courses as numbered entries set large in a display serif, each
with a printed plate drawn from its key (motif, colour and a short mark), shown in one large plate beside the list
that follows the pointer or the keyboard, and inside every entry on touch screens and narrow windows. The teaching
history follows, quiet: the courses taught, where and when, and supervision. One accent, the homepage's blue.

Text comes from content.py (C) and homekit.py (K):
  courses: K.courses(C) (kind and year from its kicker, title, blurb, link); the size of each from the course's row
  in C.WORK (its words up to the first " from " or comma); the languages only where the blurb itself says
  "In English and Russian.";
  who teaches: C.POSITIONS[0] (role, organisation); where and when: the C.POSITIONS rows whose role is a
  professorship (years, role, organisation); supervision: K.SUPERVISION.
The courses-taught line is the live page's (theme_monograph.py) words, repeated verbatim as TAUGHT; the build
asserts it still occurs there. The short labels of this design are in LABELS. render() writes index.html, the
stylesheet and the fonts into the output directory."""
import math
import random
import re
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'teaching-index'

TAUGHT = ('Parallel Programming · Computer Systems · Performance Engineering (Compiler Optimisation) · Parallel Computing '
          'Technologies · Object-oriented Programming (C++).')

LABELS = {
    'title': 'Teaching',
    'intro': 'Interactive courses I have written, then the university courses I have taught.',
    'courses_h': 'Interactive courses',
    'history_h': 'Courses taught',
    'where_h': 'Where',
    'supervision_h': 'Supervision',
    'kind': 'Kind', 'year': 'Year', 'size': 'Size', 'lang': 'Language',
    'home': 'Homepage',
    'pubs': 'Publications',
    'cv': 'CV',
    'theme': 'Theme', 'auto': 'Auto', 'light': 'Light', 'dark': 'Dark', 'auto_title': 'Auto, follows your system setting',
    'skip': 'Skip to the courses',
    'no': 'No.',
    'fonts': 'Set in Noto Serif Display and TI Sans (Hanken Grotesk), under the',
    'licence': 'SIL Open Font License',
}
# The plate of each course (K.courses key): a short mark, a motif and a hue. The hues follow the live homepage's
# plates (memory safety blue, GPU orange, neural networks green).
PLATES = {'nn': ('NN', 'lattice', 158), 'gpu': ('GPU', 'grid', 24), 'mem': ('Mem', 'stack', 231)}
PAPER = '#f6f3ec'


def esc(s):
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;'))


# ---- data, all from C and K ----
def course_rows(C):
    work = {u: d for k, y, t, d, u, lab in C.WORK if k == 'tutorial'}
    rows = []
    for i, (kicker, title, blurb, href, cta, key) in enumerate(K.courses(C)):
        kind, _, year = kicker.partition(' · ')
        d = work.get(href, '')
        size = re.split(r' from |,', d, maxsplit=1)[0].strip() if d else ''
        assert size and len(size) <= 40, (title, size)
        lang = 'English and Russian' if 'In English and Russian.' in blurb else ''
        rows.append(dict(no=i + 1, kind=kind, year=year, title=title, blurb=blurb, href=href, cta=cta, key=key,
                         size=size, lang=lang))
    return rows


def teaching_posts(C):
    return [(y, r, o) for y, r, o, d in C.POSITIONS if 'Professor' in r]


def check_taught():
    live = re.sub(r'\s+', ' ', (HERE / 'theme_monograph.py').read_text(encoding='utf-8'))
    assert TAUGHT in live, 'the courses-taught line no longer matches the live page (theme_monograph.py)'


# ---- plates: a flat field in the course's hue, a motif in paper white and a dark ink of the same hue, a
# plate-mark frame, and the mark set large in the display italic. wide=True is the landscape version for phones.
def _f(n):
    return f'{round(n * 10) / 10:g}'


def _el(tag, **a):
    return '<' + tag + ''.join(f' {k.replace("_", "-")}="{esc(v)}"' for k, v in a.items()) + '/>'


def _stack(r, p, k):
    s = ''
    for i in range(7):
        w = 300 - i * 32
        x, y = 360 - w - i * 3, 292 - i * 36
        s += (_el('rect', x=x, y=y, width=w, height=24, fill=k) if i % 3 == 1
              else _el('rect', x=x, y=y, width=w, height=24, fill=p, fill_opacity=_f(0.25 + i * 0.1)))
    for i in range(4):
        x = _f(250 + i * 26 + r.random() * 10)
        s += _el('path', d=f'M{x} 48V318', stroke=p, stroke_width=1.5, stroke_dasharray='3 6', fill='none')
    return s


def _grid(r, p, k):
    s = ''
    for i in range(10):
        for j in range(9):
            x, y, v = 46 + i * 31, 46 + j * 31, r.random()
            s += (_el('rect', x=x, y=y, width=24, height=24, fill=k) if v < 0.07 else
                  _el('rect', x=x, y=y, width=24, height=24, fill=p) if v < 0.27 else
                  _el('circle', cx=x + 12, cy=y + 12, r=1.8, fill=p))
    return s


def _lattice(r, p, k):
    s, z = '', 42
    for j in range(8):
        for i in range(9):
            x, y = 30 + i * z + (j % 2) * (z / 2), 44 + j * z * 0.84
            if x + z > 372:
                continue
            up, v = r.random() < 0.5, r.random()
            d = (f'M{_f(x)} {_f(y + z * 0.8)}L{_f(x + z / 2)} {_f(y)}L{_f(x + z)} {_f(y + z * 0.8)}Z' if up else
                 f'M{_f(x)} {_f(y)}L{_f(x + z)} {_f(y)}L{_f(x + z / 2)} {_f(y + z * 0.8)}Z')
            s += _el('path', d=d, fill=k if v < 0.06 else p if v < 0.2 else 'none', stroke=p, stroke_width=1.3)
    return s


MOTIFS = {'stack': _stack, 'grid': _grid, 'lattice': _lattice}


def _field(h):
    return f'hsl({h} 50% {_f(44 + 7 * math.cos((h - 75) * math.pi / 180))}%)'


# The motif assembles once when its plate is shown (see teach.css, "assembly"): every piece gets a start delay
# --d by its order in the drawing, so bars rise from the bottom, cells sweep left to right and triangles fill row by
# row, over about 0.6 s. Without script or under reduced motion the plate is simply drawn.
SPREAD_MS = 600


def assembly(m):
    parts = re.findall(r'<[^>]+/>', m)
    assert ''.join(parts) == m
    n = max(1, len(parts) - 1)
    return ''.join(p[:-2] + f' style="--d:{round(SPREAD_MS * i / n)}ms"/>' for i, p in enumerate(parts))


def plate_svg(key, wide=False):
    mark, motif, h = PLATES[key]
    r = random.Random('teaching-' + key)
    ink = f'hsl({h} 45% 20%)'
    w, ht = (800, 360) if wide else (400, 500)
    slot = 380 if wide else 332
    size = _f(min(210 if wide else 172, slot / (max(1.6, len(mark)) * 0.62)))
    m = assembly(MOTIFS[motif](r, PAPER, ink))
    g = (f'<g class="motif m-{motif}"><g transform="translate(392 -12) scale(1.08)">{m}</g></g>' if wide
         else f'<g class="motif m-{motif}">{m}</g>')
    return (f'<svg class="plate-art" viewBox="0 0 {w} {ht}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            + _el('rect', width=w, height=ht, fill=_field(h)) + g
            + _el('rect', x=14.5, y=14.5, width=w - 29, height=ht - 29, fill='none', stroke=PAPER, stroke_opacity=0.55, stroke_width=1)
            + f'<text class="plate-mark" x="{40 if wide else 34}" y="{ht - (48 if wide else 42)}" font-size="{size}" '
              f'fill="{PAPER}" data-fit="{slot}">{esc(mark)}</text></svg>')


# ---- page ----
def theme_control():
    opts = (('auto', LABELS['auto'], LABELS['auto_title']), ('light', LABELS['light'], ''), ('dark', LABELS['dark'], ''))
    btns = ''.join(f'<button class="theme-opt" type="button" data-v="{v}" aria-pressed="{"true" if v == "auto" else "false"}"'
                   + (f' title="{esc(t)}"' if t else '') + f'>{esc(l)}</button>' for v, l, t in opts)
    return f'<div class="theme" role="group" aria-labelledby="theme-h"><span class="theme-label" id="theme-h">{LABELS["theme"]}</span>{btns}</div>'


def entry(c):
    facts = [(LABELS['kind'], c['kind']), (LABELS['year'], c['year']), (LABELS['size'], c['size'])]
    if c['lang']:
        facts.append((LABELS['lang'], c['lang']))
    # one line of facts under the title; the labels are for screen readers, the separators for the eye
    meta = '<span class="sep" aria-hidden="true"> · </span>'.join(
        f'<span class="fact"><span class="sr">{esc(k)}: </span>{esc(v)}</span>' for k, v in facts if v)
    return f'''<li class="entry" id="c-{c["key"]}" data-key="{c["key"]}" data-no="{c["no"]:02d}" data-title="{esc(c["title"])}" data-size="{esc(c["size"])}" data-href="{esc(c["href"])}">
<div class="margin"><span class="no" aria-hidden="true">{c["no"]:02d}</span><div class="thumb" aria-hidden="true">{plate_svg(c["key"])}</div></div>
<h3 class="name"><a class="go" href="{esc(c["href"])}">{esc(c["title"])}</a></h3>
<p class="meta">{meta}</p>
<p class="about">{esc(c["blurb"])}</p>
<p class="open"><a href="{esc(c["href"])}">{esc(c["cta"])}<span aria-hidden="true"> →</span> <span class="host">{esc(c["href"].split("/")[2])}</span></a></p>
<div class="band" aria-hidden="true">{plate_svg(c["key"], wide=True)}</div>
</li>'''


def page(C, ctx):
    check_taught()
    rows = course_rows(C)
    y0, role, org, _ = C.POSITIONS[0]
    up = ctx.up
    first = rows[0]
    posts = ''.join(f'<li><span class="yr">{esc(y)}</span><span class="post"><span class="post-r">{esc(r)}</span>'
                    f'<span class="post-o">{esc(o)}</span></span></li>' for y, r, o in teaching_posts(C))
    taught = ''.join(f'<li>{esc(t)}</li>' for t in TAUGHT.rstrip('.').split(' · '))
    stage = ''.join(f'<div class="layer{" in" if c is first else ""}" data-key="{c["key"]}">{plate_svg(c["key"])}</div>' for c in rows)
    return f'''<!doctype html>
<html lang="en" data-v="{ctx.key}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{LABELS["title"]} · Alexey Paznikov</title>
<meta name="description" content="{esc(LABELS["intro"])}">
<script>try{{var t=localStorage.getItem('home-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/serif-display-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="teach.css">
</head>
<body>
<a class="skip" href="#courses">{LABELS["skip"]}</a>
{ctx.banner}
<header class="mast">
<div class="running">
<p class="who"><a class="who-name" href="{up}index.html">Alexey Paznikov</a><span class="who-role">{esc(role)}, {esc(org)}</span></p>
<nav class="site" aria-label="Site"><a href="{up}index.html">{LABELS["home"]}</a><a href="{up}publications.html">{LABELS["pubs"]}</a><a href="{up}{K.CV}">{LABELS["cv"]}</a></nav>
{theme_control()}
</div>
<div class="title-block">
<h1 class="title"><em>{LABELS["title"]}</em></h1>
<p class="intro">{esc(LABELS["intro"])}</p>
</div>
</header>
<main id="main">
<section class="courses" id="courses" tabindex="-1" aria-labelledby="courses-h">
<h2 class="label sect" id="courses-h">{LABELS["courses_h"]}</h2>
<div class="body">
<ol class="entries">
{"".join(entry(c) for c in rows)}
</ol>
<aside class="plates" aria-hidden="true"><a class="plate-link" href="{esc(first["href"])}" tabindex="-1"><figure class="plate">
<div class="stage">{stage}</div>
<figcaption><p class="cap-line"><span class="cap-no">{LABELS["no"]} {first["no"]:02d}</span></p><p class="cap-name">{esc(first["title"])}</p><p class="cap-size">{esc(first["size"])}</p></figcaption>
</figure></a></aside>
</div>
</section>
<section class="history" aria-labelledby="history-h">
<h2 class="label sect" id="history-h">{LABELS["history_h"]}</h2>
<div class="hist">
<ul class="taught">{taught}</ul>
<div class="hist-side">
<h3 class="label">{LABELS["where_h"]}</h3>
<ul class="posts">{posts}</ul>
<h3 class="label">{LABELS["supervision_h"]}</h3>
<p class="sup">{esc(K.SUPERVISION)}</p>
</div>
</div>
</section>
</main>
<footer class="colophon">
<p><a href="{up}index.html"><span aria-hidden="true">← </span>Alexey Paznikov · {LABELS["home"]}</a></p>
<p class="fonts">{LABELS["fonts"]} <a href="fonts/OFL.txt">{LABELS["licence"]}</a>.</p>
</footer>
<script>
(function(){{
var r=document.documentElement,K='home-theme',bs=[].slice.call(document.querySelectorAll('.theme-opt'));
function cur(){{return r.getAttribute('data-theme')||'auto'}}
function mark(){{bs.forEach(function(b){{b.setAttribute('aria-pressed',String(b.getAttribute('data-v')===cur()))}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{var v=b.getAttribute('data-v');
if(v==='auto'){{r.removeAttribute('data-theme');try{{localStorage.removeItem(K)}}catch(e){{}}}}
else{{r.setAttribute('data-theme',v);try{{localStorage.setItem(K,v)}}catch(e){{}}}}mark()}})}});mark();
// the large plate follows the pointer (mouse only) and the keyboard
var link=document.querySelector('.plate-link'),no=document.querySelector('.cap-no'),nm=document.querySelector('.cap-name'),sz=document.querySelector('.cap-size');
// The motif of a plate assembles once: put it in its start state without transitions, then let it go.
var still=matchMedia('(prefers-reduced-motion: reduce)');
function assemble(svg){{if(still.matches||!svg)return;svg.classList.add('prep');svg.getBoundingClientRect();
requestAnimationFrame(function(){{requestAnimationFrame(function(){{svg.classList.remove('prep')}})}})}}
var shown=null;
function show(li){{if(!link)return;var k=li.getAttribute('data-key');if(k===shown)return;shown=k;
[].forEach.call(document.querySelectorAll('.stage .layer'),function(l){{var on=l.getAttribute('data-key')===k;
if(on&&!l.classList.contains('in'))assemble(l.querySelector('svg'));l.classList.toggle('in',on)}});
[].forEach.call(document.querySelectorAll('.entry'),function(e){{e.classList.toggle('is-plate',e===li)}});
link.href=li.getAttribute('data-href');no.textContent='{LABELS["no"]} '+li.getAttribute('data-no');nm.textContent=li.getAttribute('data-title');sz.textContent=li.getAttribute('data-size')}}
shown=(document.querySelector('.stage .layer.in')||{{getAttribute:function(){{return null}}}}).getAttribute('data-key');
// the plate in each entry (touch screens, narrow windows) assembles once, when it comes into view
if(!still.matches&&window.IntersectionObserver){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{
if(e.isIntersecting){{e.target.classList.remove('wait');assemble(e.target);io.unobserve(e.target)}}}})}},{{threshold:0.35}});
[].forEach.call(document.querySelectorAll('.thumb svg,.band svg'),function(s){{if(s.getBoundingClientRect().width){{s.classList.add('wait');io.observe(s)}}}})}}
// and the large plate's first motif assembles once on arrival
if(link&&getComputedStyle(document.querySelector('.plates')).display!=='none')assemble(document.querySelector('.stage .layer.in svg'));
[].forEach.call(document.querySelectorAll('.entry'),function(li){{
li.addEventListener('pointerenter',function(e){{if(e.pointerType==='mouse')show(li)}});li.addEventListener('focusin',function(){{show(li)}})}});
// a mark wider than its slot is set smaller once the display face has loaded
function fit(){{[].forEach.call(document.querySelectorAll('text[data-fit]'),function(t){{try{{
if(!t.getAttribute('data-size'))t.setAttribute('data-size',t.getAttribute('font-size'));
var max=+t.getAttribute('data-fit'),o=+t.getAttribute('data-size'),c=+t.getAttribute('font-size'),w=t.getComputedTextLength();
if(w>0)t.setAttribute('font-size',Math.min(o,c*max/w).toFixed(1))}}catch(e){{}}}})}}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);else fit();
}})();
</script>
</body>
</html>
'''


def render(C, out, ctx):
    out = Path(out)
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    shutil.copy2(ASSETS / 'teach.css', out / 'teach.css')
    (out / 'index.html').write_text(page(C, ctx), encoding='utf-8')


render_teaching = render

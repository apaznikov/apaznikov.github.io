"""theme_teaching_programme.py: "Teaching", a sub-site of the homepage in the visual language of the lab hub's
"programme" design: a saturated band in Monograph C's blue, a heavy condensed display face, and numbered entries
each with a generated poster. The three interactive courses are the first screen; the courses taught follow, quiet.

Text: course titles, kickers, blurbs and links from homekit.courses(C); the role from C.POSITIONS; the courses
taught from the previous site's "Teaching courses:" lines (read through content.py, not retyped); supervision from
homekit.SUPERVISION. The page's own short labels are in LABELS below, and nowhere else.
Posters: drawn here from a seed per course (no image files); their marks are glyph outlines prepared once by
tp-tools/mkmarks.py into teaching-programme/marks.json, so neither the page nor the build needs the display font
for them."""
import json
import math
import re
import shutil
from pathlib import Path

import content
import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'teaching-programme'

LABELS = {
    'title': 'Teaching',
    'home': 'A. Paznikov',          # the homepage's own brand, as in its header
    'name': 'Alexey Paznikov',
    'home_aria': 'Alexey Paznikov: homepage',
    'nav': (('Research', 'index.html#research'), ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')),
    'theme': 'Theme', 'auto': 'Auto', 'light': 'Light', 'dark': 'Dark', 'auto_title': 'Follow the system setting',
    'courses_h': 'Interactive courses and tutorial',
    'read_in': 'Read in',
    'more': 'More',
    'english': 'English', 'russian': 'Русский',
    'taught_h': 'Courses taught',
    'supervision': 'Supervision',
    'back': 'Back to the homepage',
    'skip': 'Skip to the courses',
    'fonts': 'Set in Archivo and Source Serif 4 under the SIL Open Font License.',
    'desc': 'Interactive courses and a tutorial by Alexey Paznikov, in English and Russian, and the university courses he has taught.',
}
# Poster of each course (key from homekit.courses): motif and hue. The hues follow Monograph C's plates:
# memory safety in the homepage's blue, the GPU course in its warm orange, the compiler course in its green.
POSTER = {'nn': ('stack', 158), 'gpu': ('grid', 24), 'mem': ('circuit', 229)}
W, H = 320, 180


def f1(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


def rng(seed):                                   # mulberry32, as the hub's posters.js
    state = [seed & 0xffffffff]

    def r():
        state[0] = (state[0] + 0x6d2b79f5) & 0xffffffff
        t = state[0]
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xffffffff
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xffffffff)) & 0xffffffff ^ t
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296
    return r


def seed_of(text):                               # FNV-1a
    h = 2166136261
    for ch in text:
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    return h


def motif_stack(r, hmax):                        # layers: graphs lowered through passes
    s = ''
    for k in range(7):
        w = 250 - k * 26 + r() * 20
        y = 8 + k * 17
        x = W - w - 10 + (r() - .5) * 16
        if y + 11 > hmax:
            break
        s += f'<rect class="p-{"paper" if k % 3 == 1 else "ink"} mv-slide" style="--i:{k}" x="{f1(x)}" y="{y}" width="{f1(w)}" height="11"/>'
    return s


def motif_grid(r, hmax):                         # threads in a grid: warps, tiles, memory
    s, n = '', 0
    for j in range(7):
        if 8 + j * 18 + 15 > hmax:
            break
        for i in range(17):
            x, y, v = 10 + i * 18, 8 + j * 18, r()
            if v < .24:
                s += f'<rect class="p-{"paper" if v < .05 else "ink"} mv-pop" style="--i:{i}" x="{x}" y="{y}" width="15" height="15"/>'
            else:
                s += f'<rect class="p-ink" x="{x + 6}" y="{y + 6}" width="3" height="3"/>'
    return s


def motif_circuit(r, hmax):                      # traces and pads: hardware
    s = ''
    lo, hi = 8, hmax - 6
    n = max(2, int((hi - lo) // 12))
    for k in range(n):
        x, y = 40 + r() * 60, lo + 2 + k * (hi - lo - 4) / max(1, n - 1)
        d = f'M{f1(x)} {f1(y)}'
        for st in range(3):
            x += 34 + r() * 40
            d += f' H{f1(x)}'
            if st < 2:
                y = max(lo, min(hi, y + (-1 if r() < .5 else 1) * 12))
                x += 15
                d += f' L{f1(x)} {f1(y)}'
        s += f'<path class="p-ink-stroke mv-draw" style="--i:{k}" d="{d}" pathLength="1" stroke-width="3" fill="none"/>'
        s += f'<rect class="p-{"ink" if k % 3 else "paper"} mv-pop" style="--i:{k + 4}" x="{f1(x - 4)}" y="{f1(y - 4)}" width="8" height="8"/>'
    return s


MOTIFS = {'stack': motif_stack, 'grid': motif_grid, 'circuit': motif_circuit}


def poster(key, url, marks):
    motif, _ = POSTER[key]
    m = marks[key]
    mid = f'tpm-{key}'
    # The motif fills the poster above the mark and stops a clear gap short of it, so the two never touch.
    return (f'<svg class="poster-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            f'<clipPath id="{mid}"><rect width="{W}" height="{f1(m["top"] - 10)}"/></clipPath>'
            f'<rect class="p-field" width="{W}" height="{H}"/>'
            f'<g clip-path="url(#{mid})">{MOTIFS[motif](rng(seed_of(url)), m["top"] - 14)}</g>'
            f'<path class="p-mark" d="{m["d"]}"/></svg>')


def taught(C):
    """(years, role, institution, [courses]) from the previous site's "Teaching courses:" lines (a line that does not
    end in a full stop continues on the next), matched to C.POSITIONS by the institution line above it."""
    L = content.L
    orgs = {o: (y, r) for y, r, o, _ in C.POSITIONS}
    out = []
    for i, line in enumerate(L):
        if not line.startswith('Teaching courses:'):
            continue
        text, j = line, i
        while not text.endswith('.') and j + 1 < len(L):
            j += 1
            text += ' ' + L[j]
        org = next(L[k] for k in range(i, -1, -1) if L[k] in orgs)
        items = re.split(r',\s*(?![^()]*\))', text[len('Teaching courses:'):].strip().rstrip('.'))
        out.append((orgs[org][0], orgs[org][1], org, [x.strip() for x in items]))
    assert len(out) == 2 and all(len(c) >= 3 for *_, c in out), out
    return out


def page(C, ctx, marks):
    esc, up = C.esc, ctx.up
    who_y, who_role, who_org, _ = C.POSITIONS[0]
    cs = K.courses(C)
    nav = ''.join(f'<a href="{"" if h == K.CV else up}{h}">{esc(t)}</a>' for t, h in LABELS['nav'])
    theme = ''.join(f'<button class="theme-btn" type="button" value="{v}" aria-pressed="{"true" if v == "auto" else "false"}"'
                    f'{" title=" + chr(34) + LABELS["auto_title"] + chr(34) if v == "auto" else ""}>{LABELS[v]}</button>'
                    for v in ('auto', 'light', 'dark'))
    entries = []
    for n, (kicker, title, blurb, url, go, key) in enumerate(cs, 1):
        hue = POSTER[key][1]
        # The blurb's first sentence stays visible: its lead (up to the colon) in the text colour, the list after it
        # quieter. The rest of the blurb (what the course offers, its languages) folds under "More".
        m = re.match(r'(.+?\.)\s+(.+)$', blurb, flags=re.S)
        first, rest = (m.group(1), m.group(2)) if m else (blurb, '')
        assert (first + ' ' + rest).strip() == blurb.strip()
        k = first.find(': ')
        lead = (f'{esc(first[:k + 1])} <span class="list">{esc(first[k + 2:])}</span>' if k > 0 else esc(first))
        more = (f'<details class="more"><summary>{LABELS["more"]}</summary><p>{esc(rest)}</p></details>' if rest else '')
        entries.append(f'''<li class="entry" style="--h:{hue}">
<a class="poster" href="{url}" tabindex="-1" aria-hidden="true">{poster(key, url, marks)}<span class="no">{n:02d}</span></a>
<div class="head"><p class="kicker">{esc(kicker)}</p>
<h3 class="name"><a href="{url}">{esc(title)}</a></h3></div>
<div class="about"><p class="lead">{lead}</p>{more}</div>
<p class="langs"><span class="meta-label">{LABELS["read_in"]}</span>
<a class="lang" href="{url}" hreflang="en">{LABELS["english"]}</a>
<a class="lang" href="{url}ru/" hreflang="ru" lang="ru">{LABELS["russian"]}</a></p>
</li>''')
    rows = ''.join(f'''<li class="taught">
<p class="t-years">{esc(y)}</p>
<div class="t-where"><h3 class="t-org">{esc(o)}</h3><p class="t-role">{esc(r)}</p></div>
<ul class="t-courses">{"".join(f"<li>{esc(c)}</li>" for c in courses)}</ul>
</li>''' for y, r, o, courses in taught(C))
    return f'''<!doctype html>
<html lang="en" data-v="{ctx.key}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{LABELS["title"]} · Alexey Paznikov</title>
<meta name="description" content="{esc(LABELS["desc"])}">
<script>try{{var t=localStorage.getItem('home-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="preload" href="fonts/tp-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/tp-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="teaching.css">
</head>
<body>
<a class="skip" href="#courses">{LABELS["skip"]}</a>
{ctx.banner}
<header class="band">
<div class="band-in">
<div class="top">
<a class="home" href="{up}index.html" aria-label="{LABELS["home_aria"]}"><span class="arrow" aria-hidden="true">←</span><span>{LABELS["home"]}</span></a>
<nav class="site" aria-label="Homepage">{nav}</nav>
<div class="theme" role="group" aria-label="Colour theme"><span class="theme-label" aria-hidden="true">{LABELS["theme"]}</span>{theme}</div>
</div>
<div class="cover">
<h1 class="title">{LABELS["title"]}</h1>
<p class="who"><span class="who-name">{LABELS["name"]}</span> <span class="who-role">{esc(who_role)}, {esc(who_org)}</span></p>
</div>
</div>
</header>
<main id="main">
<section class="courses" id="courses" aria-labelledby="courses-h" tabindex="-1">
<h2 class="sr" id="courses-h">{LABELS["courses_h"]}</h2>
<ol class="entries">
{"".join(entries)}
</ol>
</section>
<section class="history" aria-labelledby="taught-h">
<div class="history-in">
<h2 class="h-label" id="taught-h">{LABELS["taught_h"]}</h2>
<ul class="taught-list">{rows}</ul>
<p class="supervision"><span class="h-inline">{LABELS["supervision"]}.</span> {esc(K.SUPERVISION)}</p>
</div>
</section>
</main>
<footer class="foot"><div class="foot-in">
<p class="foot-back"><a href="{up}index.html"><span aria-hidden="true">← </span>{LABELS["back"]}</a></p>
<p class="foot-col">{LABELS["fonts"].replace("SIL Open Font License", '<a href="fonts/OFL-archivo.txt">SIL Open Font License</a>')}</p>
</div></footer>
<script>
(function(){{var r=document.documentElement,bs=[].slice.call(document.querySelectorAll('.theme-btn'));
function cur(){{return r.getAttribute('data-theme')||'auto'}}
function sync(){{bs.forEach(function(b){{b.setAttribute('aria-pressed',String(b.value===cur()))}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{var v=b.value;
if(v==='auto'){{r.removeAttribute('data-theme');try{{localStorage.removeItem('home-theme')}}catch(e){{}}}}
else{{r.setAttribute('data-theme',v);try{{localStorage.setItem('home-theme',v)}}catch(e){{}}}}sync()}})}});sync();
// Hover and keyboard focus play a poster in CSS. On a touch screen, where nothing hovers, the first tap on a
// poster plays it and the next one opens the course (the title and language links open it at once).
var touch=matchMedia('(hover: none)').matches,still=matchMedia('(prefers-reduced-motion: reduce)');
[].forEach.call(document.querySelectorAll('.entry'),function(li){{var p=li.querySelector('.poster'),played=false;
p.addEventListener('click',function(e){{if(!touch||played||still.matches)return;e.preventDefault();played=true;
li.classList.remove('is-playing');void li.offsetWidth;li.classList.add('is-playing');
setTimeout(function(){{li.classList.remove('is-playing')}},1200)}})}});}})();
</script>
</body>
</html>
'''


def render(C, out, ctx):
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    shutil.copy2(ASSETS / 'teaching.css', out / 'teaching.css')
    marks = json.loads((ASSETS / 'marks.json').read_text(encoding='utf-8'))
    (out / 'index.html').write_text(page(C, ctx, marks), encoding='utf-8')


render_teaching = render

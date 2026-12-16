"""theme_raisonne.py: "Raisonné", the body of work as a numbered catalogue.

The home page is an index of the work, numbered 01..15 in three parts (research and systems, teaching, publications
by line). Every entry belongs to a research line, and every line owns one hue: the index marks, the colour plates and
the publication filters all use it, so a colour always means the same line. Each entry has a colour plate drawn here
from the entry's data (a motif of what the work does, a strip of the years it spans; for a line of papers, the papers
themselves by year). On a wide screen with a mouse one plate stands beside the index and shows the entry under the
pointer or the keyboard focus; on touch screens and narrow windows every entry carries its own plate inline.

Type: Instrument Sans (text UI, condensed bold numerals) and Literata (reading text, titles); static subset instances
in raisonne/fonts, renamed "Rs Sans" / "Rs Serif". render(C, out, ctx) writes the variant."""
import hashlib
import html
import re
import shutil
from pathlib import Path

import homekit as K

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'raisonne'

# ============================================================================================================
# EDITORIAL TABLES: the research lines, which line each paper and each work belongs to. This is the owner's call;
# change it here and rebuild. LINES fixes the order and the labels (the hues are in raisonne/raisonne.css, one
# --<key> block per line); RULES files papers by title; OVERRIDE pins single papers; WORK_LINE files the works.
# ============================================================================================================
# ---- research lines: (key, label, gloss). The labels are the areas the live page already names, plus the three the
# work itself needs (memory safety, distributed systems, machine learning).
LINES = [
    ('perf', 'Performance engineering', 'compilers, LLVM, profiling'),
    ('safe', 'Memory safety', 'capability hardware'),
    ('mt', 'Multithreading', 'locks, concurrent data structures'),
    ('hpc', 'HPC and MPI', 'collectives, remote memory access, mapping'),
    ('dist', 'Distributed systems', 'grid scheduling, reliability'),
    ('ml', 'Machine learning', 'neural networks in computation'),
]
LABEL = {k: l for k, l, _ in LINES}

# Each paper is filed by the first rule whose pattern matches its text; OVERRIDE (start of the entry -> line) wins.
RULES = [
    ('ml', r'neural network|pre-trained|self-organized maps'),
    ('perf', r'race detection|compiler|efficiency analysis tools'),
    ('hpc', r'mapping'),
    ('dist', r'schedul|grid|geographically|reliability|effectiveness of functioning|atomic broadcast|'
             r'resources management|task streams|multiprogramming'),
    ('hpc', r'\bmpi\b|remote memory access|pgas|chapel|collective|cluster|broadcast'),
    ('mt', r'lock|transactional|atomic|pool|priority queue|affinity|multithreaded|concurrent|thread-safe'),
]
# start of the citation text (as in content.py) -> line key; wins over RULES. Example:
#   'Paznikov A. Optimization of Remote Core Locking synchronization': 'mt',
OVERRIDE = {}


def line_of(p):
    """The research line of a paper, from its title (the whole citation if the title cannot be cut out)."""
    for start, k in OVERRIDE.items():
        if p['text'].startswith(start):
            return k
    s = K.split(p['text'])
    t = (p.get('title') or (s[1] if s else p['text'])).lower()
    for k, pat in RULES:
        if re.search(pat, t):
            return k
    raise SystemExit('theme_raisonne: no research line fits the paper "' + p['text'][:70] + '..."; add a pattern to RULES '
                     'or the start of the entry to OVERRIDE in _src/theme_raisonne.py.')


def work_line(title, desc):
    """A work's line: WORK_LINE, else the paper rules applied to its title and description, else Performance engineering."""
    if title in WORK_LINE:
        return WORK_LINE[title]
    t = (title + ' ' + desc).lower()
    return next((k for k, pat in RULES if re.search(pat, t)), 'perf')


# the work (C.WORK and the courses) by title -> line
WORK_LINE = {
    'Faster data-race detection': 'perf', 'LLVM toolchain for Capstone': 'safe', 'WTC: compiling concurrent queues': 'mt',
    'Data layout optimisation in LLVM': 'perf', 'Collectives for MPI RMA': 'hpc', 'Relaxed distributed data structures': 'hpc',
    'Delegation-based locks': 'mt', 'Compiling neural networks': 'perf', 'GPU from the inside': 'hpc',
    'Memory safety in hardware': 'safe',
}
# the live page's three research areas, word for word, for the matching lines
AREAS = {
    'perf': 'Microarchitecture-aware optimisation, data and code layout, vectorisation, LLVM and Clang transformations, '
            'profiling and instrumentation.',
    'hpc': 'Task mapping, collective operations, one-sided communication (MPI RMA), hybrid models, distributed data structures.',
    'mt': 'Scalable locks, lock-free, relaxed and persistent concurrent data structures, transactional and non-volatile '
          'memory, OpenMP.',
}
NO_LINK = 'No public code'   # for the works C.WORK lists without a link
KIND = {'research': 'Research', 'code': 'System', 'tutorial': 'Course'}
FIRST, LAST = 2007, 2026


def ver(out, name):
    return f'{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def numbered(C):
    """Publications newest first, each with a fixed number N..1 shared by both pages; filtering never renumbers."""
    order = sorted(C.PUBS, key=lambda p: -p['year'])
    return [(len(order) - i, p) for i, p in enumerate(order)]


def span(years):
    """'2024–' -> (2024, LAST, True); '2021–2023' -> (2021, 2023, False); '2026' -> (2026, 2026, False)."""
    ys = [int(y) for y in re.findall(r'\d{4}', years)]
    if years.strip().endswith('–'):
        return ys[0], LAST, True
    return ys[0], ys[-1], False


def rnd(seed):
    """A small deterministic generator, so a plate is the same on every build."""
    h = hashlib.sha256(seed.encode()).digest()
    i = 0
    while True:
        yield h[i % 32] / 255
        i += 1
        if i % 32 == 0:
            h = hashlib.sha256(h).digest()


# ---- plate motifs: SVG drawn in a 400 x 260 box; classes f (ink fill), t (tint fill), s (ink stroke), u (tint stroke)
def m_race(e):
    """Faster data-race detection: a field of memory accesses; the filled ones keep their instrumentation, the
    hollow ones are proven race-free and lose it (1.9x faster ~ about half removed)."""
    g, out, r = 15, [], rnd(e['title'])
    for row in range(9):
        for col in range(16):
            x, y = 44 + col * 20, 36 + row * 20
            keep = next(r) < 0.53
            out.append(f'<rect class="{"f" if keep else "o"}" x="{x}" y="{y}" width="{g}" height="{g}"/>')
    return ''.join(out)


def m_code(e):
    """LLVM toolchain for Capstone: a listing of machine code in which the capability instructions stand out."""
    r, out = rnd(e['title']), []
    for i in range(11):
        y = 30 + i * 19
        ind = 0 if i in (0, 10) else 24 + (16 if i in (4, 5, 6) else 0)
        w = 80 + next(r) * 170
        cap = i in (2, 4, 6, 7, 9)
        out.append(f'<rect class="{"f" if cap else "t"}" x="{60 + ind}" y="{y}" width="{w:.0f}" height="9"/>')
        if cap:
            out.append(f'<path class="s" d="M{50 + ind} {y - 2}h-6v13h6" stroke-width="2.5"/>')
    return ''.join(out)


def m_queue(e):
    """WTC: threads feeding one queue, which the compiler specialises (here: four producers, one consumer)."""
    out = []
    for i in range(4):
        y = 46 + i * 44
        out.append(f'<path class="s" d="M40 {y}H96C150 {y} 140 130 186 130" stroke-width="3"/>')
        out.append(f'<circle class="f" cx="40" cy="{y}" r="7"/>')
    for k in range(6):
        out.append(f'<rect class="{"f" if k < 4 else "o"}" x="{196 + k * 26}" y="110" width="20" height="40"/>')
    out.append('<path class="s" d="M196 100h152M196 160h152" stroke-width="2"/>')
    out.append('<path class="s" d="M352 130H372" stroke-width="3"/><circle class="f" cx="378" cy="130" r="7"/>')
    return ''.join(out)


def m_layout(e):
    """Data layout: a structure's fields, hot ones scattered among cold ones; after the pass, the hot ones together
    and the cold ones split off."""
    hot = [1, 0, 0, 1, 0, 1, 0, 0, 1]
    hs = [18, 12, 24, 18, 12, 14, 30, 12, 18]
    out, y = [], 26
    for h, w in zip(hot, hs):
        out.append(f'<rect class="{"f" if h else "o"}" x="60" y="{y}" width="110" height="{w}"/>')
        y += w + 4
    out.append('<path class="s" d="M196 130h40m-10 -8l10 8l-10 8" stroke-width="3"/>')
    y = 26
    for h, w in zip(hot, hs):
        if h:
            out.append(f'<rect class="f" x="262" y="{y}" width="110" height="{w}"/>')
            y += w + 4
    y += 22
    for h, w in zip(hot, hs):
        if not h:
            out.append(f'<rect class="o" x="262" y="{y}" width="110" height="{w}"/>')
            y += w + 4
    return ''.join(out)


def m_tree(e):
    """Collectives for MPI RMA: a binomial-tree broadcast over 16 processes, one arc per message, higher arcs first."""
    out, xs = [], [32 + i * 22.4 for i in range(16)]
    for rnd_, d in enumerate((8, 4, 2, 1)):
        for s in range(0, 16, 2 * d):
            a, b = xs[s], xs[s + d]
            h = 26 + 44 * (3 - rnd_)
            out.append(f'<path class="{"s" if rnd_ < 2 else "u"}" d="M{a:.1f} 200C{a:.1f} {200 - h * 1.25:.1f} {b:.1f} {200 - h * 1.25:.1f} {b:.1f} 200" stroke-width="{3 - rnd_ * 0.5}"/>')
    for i, x in enumerate(xs):
        out.append(f'<rect class="f" x="{x - 7:.1f}" y="204" width="14" height="14"/>' if i == 0 else
                   f'<rect class="t" x="{x - 7:.1f}" y="204" width="14" height="14"/>')
    return ''.join(out)


def m_relaxed(e):
    """Relaxed distributed data structures: one logical queue kept as several, each operation picks a lane."""
    r, out = rnd(e['title']), []
    for lane in range(5):
        y = 34 + lane * 42
        n = 3 + int(next(r) * 7)
        out.append(f'<path class="u" d="M40 {y + 30}H372" stroke-width="1.5"/>')
        for k in range(n):
            out.append(f'<rect class="{"f" if k == n - 1 else "t"}" x="{352 - k * 26}" y="{y + 4}" width="20" height="22"/>')
    return ''.join(out)


def m_locks(e):
    """Delegation-based locks: one server core runs every critical section; client cores send it requests."""
    import math
    out = []
    cx, cy = 200, 130
    for i in range(10):
        a = math.pi * 2 * i / 10 - math.pi / 2
        x, y = cx + math.cos(a) * 150, cy + math.sin(a) * 102
        out.append(f'<path class="u" d="M{x:.1f} {y:.1f}L{cx + math.cos(a) * 44:.1f} {cy + math.sin(a) * 34:.1f}" stroke-width="2"/>')
        out.append(f'<rect class="t" x="{x - 11:.1f}" y="{y - 11:.1f}" width="22" height="22"/>')
    out.append(f'<rect class="f" x="{cx - 32}" y="{cy - 26}" width="64" height="52"/>')
    return ''.join(out)


def m_fusion(e):
    """Compiling neural networks: three operations of relu(x @ W + b) fused into one kernel."""
    out = ['<path class="u" d="M92 70H196M92 130C150 130 160 74 196 72M92 190C150 190 160 134 196 132M262 86V114M262 146V174" stroke-width="2.5"/>']
    for y in (58, 118, 178):
        out.append(f'<rect class="t" x="40" y="{y}" width="52" height="26" rx="13"/>')
    for y in (58, 118, 178):
        out.append(f'<rect class="f" x="196" y="{y}" width="132" height="28" rx="14"/>')
    out.append('<rect class="s" x="176" y="38" width="172" height="188" stroke-width="2.5" stroke-dasharray="7 6"/>')
    return ''.join(out)


def m_warp(e):
    """GPU from the inside: one warp of 32 lanes runs both sides of a branch, one pass after the other."""
    out = []
    for p, y in enumerate((60, 140)):
        for k in range(32):
            on = (k < 16) if p == 0 else (k >= 16)
            out.append(f'<rect class="{"f" if on else "o"}" x="{24 + k * 11.2:.1f}" y="{y}" width="8" height="58"/>')
    out.append('<path class="s" d="M203 40V220" stroke-width="2" stroke-dasharray="4 5"/>')
    return ''.join(out)


def m_cap(e):
    """Memory safety in hardware: a capability over a 16-byte buffer; the access one past the end is refused."""
    out = ['<path class="s" d="M42 112V84H330V112" stroke-width="3"/>']
    for k in range(19):
        x = 42 + k * 18
        out.append(f'<rect class="{"f" if k < 16 else "o"}" x="{x + 1.5}" y="120" width="14" height="40"/>')
    x = 42 + 16 * 18
    out.append(f'<path class="s" d="M{x + 8} 214V176m-9 12l9 -12l9 12" stroke-width="3"/>')
    out.append(f'<path class="s" d="M{x - 2} 112l20 56m0 -56l-20 56" stroke-width="3"/>')
    return ''.join(out)


def m_generic(e):
    """A work this module has no picture for yet: a field of squares seeded by its title."""
    r, out = rnd(e['title']), []
    for row in range(6):
        for col in range(12):
            v = next(r)
            out.append(f'<rect class="{"f" if v < .3 else "t" if v < .6 else "u"}" x="{50 + col * 26}" y="{40 + row * 30}" width="20" height="20"/>')
    return ''.join(out)


# what each picture shows, in one plain line (shown under the plate)
WHAT = {
    'Faster data-race detection': 'Memory accesses: filled ones keep their race checks, hollow ones cannot race and lose them.',
    'LLVM toolchain for Capstone': 'Machine code: the bracketed lines are capability instructions.',
    'WTC: compiling concurrent queues': 'Four threads feed one queue, which the compiler specialises for that use.',
    'Data layout optimisation in LLVM': "A structure's fields: hot ones (filled) are grouped, cold ones split off.",
    'Collectives for MPI RMA': 'A binomial-tree broadcast over 16 processes, one arc per message.',
    'Relaxed distributed data structures': 'One logical queue kept as five; each operation picks a lane.',
    'Delegation-based locks': 'One server core runs every critical section; the other cores send it requests.',
    'Compiling neural networks': 'Three operations of relu(x @ W + b) fused into one kernel.',
    'GPU from the inside': 'One warp of 32 lanes runs both sides of a branch, one pass after the other.',
    'Memory safety in hardware': 'A capability over a 16-byte buffer: the access one past its end is refused.',
}
SPAN = 'The bar marks the years of the work.'

MOTIF = {'Faster data-race detection': m_race, 'LLVM toolchain for Capstone': m_code, 'WTC: compiling concurrent queues': m_queue,
         'Data layout optimisation in LLVM': m_layout, 'Collectives for MPI RMA': m_tree,
         'Relaxed distributed data structures': m_relaxed, 'Delegation-based locks': m_locks,
         'Compiling neural networks': m_fusion, 'GPU from the inside': m_warp, 'Memory safety in hardware': m_cap}


def m_papers(papers):
    """A line of publications: one square per paper standing over its year on the plate's FIRST..LAST axis (the
    figure and the axis are both drawn at the plate's full width, so they line up); journals filled, conference
    papers hollow, preprints dashed. Returns (svg body, viewBox height)."""
    out, col = [], {}
    step = 360 / (LAST - FIRST + 1)
    top = max(sum(p['year'] == y for p in papers) for y in {p['year'] for p in papers})
    h = top * step + 4
    for p in sorted(papers, key=lambda p: (p['year'], p['kind'] != 'journal')):
        k = col.get(p['year'], 0)
        col[p['year']] = k + 1
        x, y = 20 + (p['year'] - FIRST) * step, h - (k + 1) * step
        cls = {'journal': 'f', 'conference': 'o', 'preprint': 'o d'}[p['kind']]
        out.append(f'<rect class="{cls}" x="{x + 2.5:.1f}" y="{y + 1:.1f}" width="{step - 5:.1f}" height="{step - 5:.1f}"/>')
    return ''.join(out), h


def axis(a=None, b=None):
    """The FIRST..LAST axis every plate shares, with the years a work spans (none for a line of papers)."""
    step = 360 / (LAST - FIRST + 1)
    ticks = ''.join(f'<path class="o tk" d="M{20 + i * step:.1f} {2 if (FIRST + i) % 5 == 0 else 6}V12"/>' for i in range(LAST - FIRST + 2))
    bar = ''
    if a is not None:
        x0, x1 = 20 + (a - FIRST) * step, 20 + (b - FIRST + 1) * step
        bar = f'<rect class="f" x="{x0:.1f}" y="3" width="{x1 - x0:.1f}" height="9"/>'
    return (f'<div class="pl-axis"><svg viewBox="0 0 400 14" preserveAspectRatio="none">{ticks}{bar}</svg>'
            f'<span>{FIRST}</span><span>{LAST}</span></div>')


NUMBERS = {'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13,
           'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20}


def parts_of(blurb):
    """(n, unit) for a course from its own blurb: 'in sixteen chapters' -> (16, 'chapters'); 'Nine short C programs'
    -> (9, 'programs'); None if the blurb does not say."""
    m = re.search(r'\b(' + '|'.join(NUMBERS) + r')\s+(chapters|short C programs|C programs)', blurb, re.I)
    return (NUMBERS[m.group(1).lower()], 'chapters' if 'chapter' in m.group(2) else 'programs') if m else None


def blocks(n, unit):
    """A course's strip: one block per chapter (or program), instead of a timeline."""
    w = 360 / n
    bars = ''.join(f'<rect class="f" x="{20 + i * w + 1.5:.1f}" y="3" width="{w - 3:.1f}" height="9"/>' for i in range(n))
    return (f'<div class="pl-axis"><svg viewBox="0 0 400 14" preserveAspectRatio="none">{bars}</svg>'
            f'<span>{n} {unit}</span><span></span></div>')


def plate(C, no, e):
    """The colour plate of one entry: a figure in the entry's hue. Decorative beside the entry's own text, so the
    whole plate is aria-hidden; everything it says is said by the entry."""
    fig = e['motif']
    head = (f'<span class="pl-no">{no:02d}</span><span class="pl-meta"><span class="pl-line">{C.esc(e.get("tag") or LABEL[e["line"]])}</span>'
            f'<span>{C.esc(e["kind"])} · {C.esc(e["years"])}</span></span>')
    cap = (f'<span class="pl-title">{C.esc(e["title"])}</span>'
           f'<span class="pl-desc">{C.esc(e.get("cap", e["desc"]))}</span>'
           + (f'<span class="pl-go">{C.esc(e["go"])} <span>{e["arrow"]}</span></span>' if e.get('href')
              else f'<span class="pl-go">{NO_LINK}</span>'))
    return (f'<figure class="plate" data-line="{e["line"]}" aria-hidden="true">'
            f'<div class="pl-head">{head}</div>'
            + f'<div class="pl-art{" pl-chart" if e.get("list") else ""}">'
            + (f'<ol class="pl-list">{e["list"]}</ol>' if e.get('list') else '')
            + f'<svg class="pl-fig" viewBox="0 0 400 {e.get("vh", 260):g}">{fig}</svg></div>'
            f'{e["strip"]}<p class="pl-what">{C.esc(e["what"])}</p><figcaption>{cap}</figcaption></figure>')


def entries(C):
    """The catalogue: three parts of numbered entries."""
    work = [w for w in C.WORK if w[0] != 'tutorial']
    parts = []
    items = []
    for k, y, t, d, u, lab in work:
        a, b, on = span(y)
        items.append(dict(title=t, desc=d, years=y, kind=KIND.get(k, k.capitalize()), line=work_line(t, d), href=u,
                          go=lab, arrow='↗', motif=MOTIF.get(t, m_generic)({'title': t}), strip=axis(a, b),
                          what=WHAT.get(t, SPAN) + (' ' + SPAN if t in WHAT else '')))
    parts.append(('research', 'Research and systems', items))
    items = []
    for kick, t, blurb, u, go, key in K.courses(C):
        w = next((w for w in C.WORK if w[2] == t), ('tutorial', re.search(r'\d{4}', kick).group(0), t, blurb, u, go))
        a, b, on = span(w[1])
        pc = parts_of(blurb)
        strip = blocks(*pc) if pc else axis(a, b)
        tail = f' The bar shows its {pc[0]} {pc[1]}.' if pc else ' ' + SPAN
        tag = kick.split('·')[0].strip()            # 'Interactive course' / 'Interactive tutorial'
        size = f'{pc[0]} {pc[1]}' if pc else tag.split()[-1].capitalize()
        items.append(dict(title=t, desc=blurb, cap=w[3], years=w[1], kind=size, tag=tag, line=work_line(t, w[3]), href=u,
                          go=go, arrow='→', motif=MOTIF.get(t, m_generic)({'title': t}), strip=strip,
                          what=WHAT.get(t, '') + tail))
    parts.append(('teaching', 'Teaching', items))
    items = []
    for key, label, gloss in LINES:
        ps = [p for p in C.PUBS if p['line'] == key]
        if not ps:
            continue
        ys = sorted(p['year'] for p in ps)
        nj = sum(p['kind'] == 'journal' for p in ps)
        nc = sum(p['kind'] == 'conference' for p in ps)
        npp = sum(p['kind'] == 'preprint' for p in ps)
        bits = [f'{nj} journal' if nj else '', f'{nc} conference' if nc else '', f'{npp} preprint' if npp else '']
        tally = ', '.join(b for b in bits if b)
        desc = (f'{AREAS[key]} {len(ps)} papers: {tally}.' if key in AREAS else f'{len(ps)} papers on {gloss}: {tally}.')
        art, vh = m_papers(ps)
        recent = sorted(ps, key=lambda p: -p['year'])[:4]
        newest = ''.join(f'<li><span>{p["year"]}</span>{C.esc(pub_title(p))}</li>' for p in recent)
        items.append(dict(title=label, desc=desc, years=f'{ys[0]}–{ys[-1]}' if ys[0] != ys[-1] else str(ys[0]),
                          kind='Papers', line=key, href=f'publications.html#line={key}',
                          go=f'Show the {len(ps)} papers', arrow='→', motif=art, vh=vh, strip=axis(), list=newest,
                          what='One square per paper, over its year: filled for journals, hollow for conferences'
                               + (', dashed for a preprint.' if npp else '.')))
    parts.append(('papers', 'Publications by line', items))
    return parts


THEME_CTL = ('<div class="theme" role="group" aria-label="Colour theme">'
             '<button type="button" data-t="auto" aria-pressed="true">Auto</button>'
             '<button type="button" data-t="light" aria-pressed="false">Light</button>'
             '<button type="button" data-t="dark" aria-pressed="false">Dark</button></div>')


def shell(C, ctx, out, title, desc, current, body, js):
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
                  for t, h in (('Research', 'index.html#work'), ('Teaching', 'index.html#teaching'),
                               ('Publications', 'publications.html'), ('CV', K.CV), ('Contact', 'index.html#contact')))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{C.esc(title)}</title>
<meta name="description" content="{C.esc(desc)}">
<meta property="og:title" content="{C.esc(title)}"><meta property="og:description" content="{C.esc(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%231f3cc7'/%3E%3Crect x='6' y='6' width='8' height='8' fill='%23fff'/%3E%3Crect x='18' y='6' width='8' height='8' fill='%23f0b429'/%3E%3Crect x='6' y='18' width='8' height='8' fill='%23e0502a'/%3E%3Crect x='18' y='18' width='8' height='8' fill='%2300a36c'/%3E%3C/svg%3E">
{K.HEAD_JS}
<link rel="preload" href="fonts/serif-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/sans-cond-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(out, 'raisonne.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ctx.banner}
<header class="top"><div class="bar">
<a class="brand" href="index.html">Alexey <span>Paznikov</span></a>
<nav aria-label="Site">{nav}</nav>
{THEME_CTL}
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>Last updated December 2026 · <a href="https://github.com/apaznikov">github.com/apaznikov</a></p>
<p>Set in Instrument Sans and Literata. Colours mark the research lines; the pictures are drawn from the work itself.</p>
</div></footer>
<script src="{ver(out, 'raisonne.js')}"></script>
{C.MAIL_JS}
{js}
</body>
</html>
'''


def legend(C, counts=True, tag='ul'):
    n = {k: sum(p['line'] == k for p in C.PUBS) for k, _, _ in LINES}
    return ''.join(f'<li data-line="{k}"><span class="sw" aria-hidden="true"></span>{C.esc(l)}</li>' for k, l, _ in LINES)


def entry(C, no, e):
    esc = C.esc
    title = (f'<a class="en-t" href="{esc(e["href"])}">{esc(e["title"])}</a>' if e.get('href')
             else f'<span class="en-t">{esc(e["title"])}</span>')
    go = (f'<span class="en-go">{esc(e["go"])} <span aria-hidden="true">{e["arrow"]}</span></span>' if e.get('href')
          else f'<span class="en-go none">{NO_LINK}</span>')
    return (f'<li class="en" data-line="{e["line"]}" data-no="{no:02d}">'
            f'<span class="en-no" aria-hidden="true">{no:02d}</span>'
            f'<div class="en-b"><h4 class="en-h">{title}</h4>'
            f'<p class="en-m"><span class="ln">{esc(e.get("tag") or LABEL[e["line"]])}</span> · {esc(e["kind"])} · {esc(e["years"])}</p>'
            f'<p class="en-d">{esc(e["desc"])}</p>{go}</div>'
            f'{plate(C, no, e)}</li>')


def pub_title(p):
    s = K.split(p['text'])
    return p.get('title') or (s[1].strip().rstrip('.') if s else p['text'][:90])


def pub_parts(C, p):
    """(title html, authors html, venue html) or None when the citation's shape is not recognised."""
    s = K.split(p['text'])
    if not s:
        return None
    a, t, v = s
    t = t.strip()
    _, v = K.venue_clean(v)
    return C.title_html(p, t.rstrip('.')), C.mark_self(a.strip().rstrip(',')), C.esc(v.strip())


def shown_title(C, p):
    """The title exactly as the entry shows it (the linked words), so a link's hidden label matches what is on screen."""
    parts = pub_parts(C, p)
    m = re.search(r'<a [^>]*>(.*?)</a>', parts[0] if parts else C.pub_html(p))
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) if m else pub_title(p)


def pub_item(C, n, p, meta=True):
    parts = pub_parts(C, p)
    if parts:
        t, a, v = parts
        v = '' if v.strip('(). ') == 'preprint' else v   # the Preprint tag below says it
        body = f'<p class="pt">{t}</p><p class="pa">{a}</p>' + (f'<p class="pv">{v}</p>' if v else '')
    else:
        body = f'<p class="pt pfull">{C.pub_html(p)}</p>'
    m = ''
    if meta:
        bits = [f'<span class="ln">{C.esc(LABEL[p["line"]])}</span>', {'journal': 'Journal', 'conference': 'Conference',
                                                                        'preprint': 'Preprint'}[p['kind']]]
        if p['ru']:
            bits.append('In Russian')
        if p.get('url'):
            lab = 'PDF' if p['url'].endswith('.pdf') else 'DOI'
            bits.append(f'<a href="{C.esc(p["url"])}">{lab} <span aria-hidden="true">↗</span>'
                        f'<span class="sr-only">: {C.esc(shown_title(C, p))}</span></a>')
        m = f'<p class="pm">{" · ".join(bits)}</p>'
    return (f'<li class="pub" id="p{n}" data-line="{p["line"]}" data-kind="{p["kind"]}" data-year="{p["year"]}" '
            f'data-ru="{int(p["ru"])}"><span class="pno">{n}</span><div class="pb">{body}{m}</div></li>')


def home(C, ctx, out):
    esc = C.esc
    links = ''.join(f'<li>{C.link(t, h)}</li>' for t, h in C.LINKS if h != 'publications.html')
    short, full = K.now_items(C, short=True), K.now_items(C)
    items_now = [short[0], next(x for x in full if K.ATC in x[1]), short[-1]]   # the paper item with its title
    now = ''.join(f'<li><span class="d">{d}</span><span>{h}</span></li>' for d, h in items_now)
    parts = entries(C)
    contents, k0 = '', 1
    for i, (key, label, items) in enumerate(parts):
        hid = {'research': 'work', 'teaching': 'teaching', 'papers': 'lines'}[key]
        contents += (f'<li><a href="#{hid}"><span class="pn">{"I II III".split()[i]}</span>{esc(label)}'
                     f' <span class="pr">{k0:02d}–{k0 + len(items) - 1:02d}</span></a></li>')
        k0 += len(items)
    no, cat = 0, ''
    for i, (key, label, items) in enumerate(parts):
        lis = ''
        for e in items:
            no += 1
            lis += entry(C, no, e)
        extra = ''
        if key == 'teaching':
            extra = (f'<p class="part-note"><b>Courses taught.</b> Parallel Programming · Computer Systems · Performance '
                     f'Engineering (Compiler Optimisation) · Parallel Computing Technologies · Object-oriented Programming '
                     f'(C++). <b>Supervision.</b> {K.SUPERVISION}</p>')
        if key == 'papers':
            extra = (f'<p class="part-note"><a href="publications.html">All {len(C.PUBS)} publications, with search and '
                     f'filters <span aria-hidden="true">→</span></a></p>')
        hid = {'research': 'work', 'teaching': 'teaching', 'papers': 'lines'}[key]
        cat += (f'<section class="part" id="{hid}" aria-labelledby="{hid}-h">'
                f'<h3 class="part-h" id="{hid}-h"><span class="part-n">{"I II III".split()[i]}</span>{esc(label)}</h3>'
                f'<ol class="index">{lis}</ol>{extra}</section>')
    recent = ''.join(pub_item(C, n, p, meta=True) for n, p in numbered(C)[:5])
    pos = ''.join(f'<li><span class="yr">{esc(y)}</span><div><h3>{esc(r)}</h3><p class="org">{esc(o)}</p><p>{esc(d)}</p></div></li>'
                  for y, r, o, d in C.POSITIONS)
    grants = ''.join(f'<li>{esc(g)}</li>' for g in C.GRANTS)
    comm = ''.join(f'<li>{esc(c)}</li>' for c in C.COMMITTEES)
    hon = ''.join(f'<li>{esc(h)}</li>' for h in C.HONORS)
    body = f'''
<section class="mast wrap" aria-labelledby="name">
<figure class="portrait"><img src="photo-480.webp" width="240" height="320" alt="Alexey Paznikov"></figure>
<div class="who">
<h1 id="name">Alexey <span>Paznikov</span></h1>
<p class="role">Senior Research Fellow · National University of Singapore</p>
<p class="lede">I work on making parallel programs fast and correct on the machines they actually run on: performance
engineering, compilers, MPI and multithreading. {K.LEDE_TAIL}</p>
<ul class="links" aria-label="Contact and profiles">{links}</ul>
<nav class="parts" aria-label="The work, in three parts"><ol>{contents}</ol></nav>
</div>
<aside class="now" aria-labelledby="now-h"><h2 id="now-h">Now</h2><ul>{now}</ul></aside>
</section>

<section class="cat wrap" aria-labelledby="cat-h">
<div class="cat-body">
<div class="cat-list">
<div class="cat-head">
<h2 id="cat-h">The work</h2>
<p class="sr-only">Numbered entries in three parts: research and systems, teaching, and publications by research line. Each colour marks one line:</p>
<ul class="legend" aria-label="Research lines and their colours">{legend(C)}</ul>
</div>
{cat}</div>
<div class="stage" aria-hidden="true"></div>
</div>
</section>

<section class="wrap row" aria-labelledby="pubs-h">
<h2 class="row-h" id="pubs-h">Recent publications</h2>
<div class="row-b">
<ol class="pubs">{recent}</ol>
<p><a class="more" href="publications.html">All {len(C.PUBS)} publications, with search and filters <span aria-hidden="true">→</span></a></p>
</div>
</section>

<section class="wrap row" id="experience" aria-labelledby="exp-h">
<h2 class="row-h" id="exp-h">Experience</h2>
<div class="row-b">
<ul class="cv">{pos}</ul>
<p class="edu"><b>Education.</b> Ph.D. in Computer Science (2010–2013) and M.S. in Computer Science (2005–2010),
Siberian State University of Telecommunications and Information Sciences, Novosibirsk.
<a href="{ctx.up}publications/Paznikov-Thesis-2013.pdf">Thesis (PDF)</a>.</p>
</div>
</section>

<section class="wrap row" aria-labelledby="svc-h">
<h2 class="row-h" id="svc-h">Grants and service</h2>
<div class="row-b">
<details open><summary><span>Research grants, as principal investigator</span><span class="ct">{len(C.GRANTS)}</span></summary><ul class="plain">{grants}</ul></details>
<details><summary><span>Program committees and editorial boards</span><span class="ct">{len(C.COMMITTEES)}</span></summary><ul class="plain">{comm}</ul></details>
<details><summary><span>Honours and awards</span><span class="ct">{len(C.HONORS)}</span></summary><ul class="plain">{hon}</ul></details>
</div>
</section>

<section class="wrap row" id="contact" aria-labelledby="ct-h">
<h2 class="row-h" id="ct-h">Contact</h2>
<div class="row-b">
<p class="mail"><a href="#contact" data-mail="{C.MAIL}">{C.MAIL}</a></p>
<p class="contact">{K.contact_links()} · <a href="{K.CV}">CV (PDF)</a></p>
</div>
</section>
'''
    return shell(C, ctx, out, 'Alexey Paznikov', 'Senior Research Fellow at NUS: performance engineering, compilers and '
                 'parallel systems; data-race detection.', 'index.html', body, '')


def publications(C, ctx, out):
    esc = C.esc
    nums = numbered(C)
    years = []
    for n, p in nums:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append((n, p))
    groups = ''.join(
        f'<section class="yr-g" data-year="{y}" aria-labelledby="y{y}"><h2 class="yr-h" id="y{y}"><span>{y}</span></h2>'
        f'<ol class="pubs">{"".join(pub_item(C, n, p) for n, p in items)}</ol></section>' for y, items in years)
    span_ = sorted(p['year'] for p in C.PUBS)
    cnt = lambda f: sum(1 for p in C.PUBS if f(p))
    chips = (f'<button type="button" data-v="all" aria-pressed="true">All <span class="c">{len(C.PUBS)}</span></button>' +
             ''.join(f'<button type="button" data-v="{k}" data-line="{k}" aria-pressed="false"><span class="sw" aria-hidden="true">'
                     f'</span>{esc(l)} <span class="c">{cnt(lambda p, k=k: p["line"] == k)}</span></button>'
                     for k, l, _ in LINES if cnt(lambda p, k=k: p['line'] == k)))
    kinds = ''.join(f'<button type="button" data-v="{v}" aria-pressed="{"true" if v == "all" else "false"}">{l}</button>'
                    for v, l in (('all', 'All'), ('journal', 'Journal'), ('conference', 'Conference'), ('preprint', 'Preprint')))
    yopts = '<option value="all">All years</option>' + ''.join(f'<option value="{y}">{y}</option>' for y, _ in years)
    # the year chart: one square per paper, coloured by line, above its year (also a year filter on wide screens)
    cols = ''
    for y in range(span_[0], span_[-1] + 1):
        ps = sorted([(n, p) for n, p in nums if p['year'] == y], key=lambda np: [k for k, _, _ in LINES].index(np[1]['line']))
        sq = ''.join(f'<i data-line="{p["line"]}" data-n="{n}" class="{p["kind"]}"></i>' for n, p in ps)
        cols += (f'<div class="col" data-y="{y}"{"" if ps else " data-empty"} title="{y}: {len(ps)} paper{"s" if len(ps) != 1 else ""}">'
                 f'<span class="sq">{sq}</span><span class="yl">{"’" + str(y)[2:]}</span></div>')
    body = f'''
<section class="wrap pmast" aria-labelledby="pt">
<div class="pmast-t">
<h1 id="pt">Publications</h1>
<p class="lede">{len(C.PUBS)} journal articles, conference papers and preprints, {span_[0]}–{span_[-1]}, newest first; numbered from 1 (the oldest) to {len(C.PUBS)} (the newest). Each colour is a research line, as on the <a href="index.html#lines">home page</a>. The 2020
online-first entry of the Journal of Supercomputing paper is folded into its 2021 volume.</p>
</div>
<figure class="chart" aria-hidden="true"><div class="cols">{cols}</div>
<figcaption>Papers per year, coloured by line: filled squares are journal articles, hollow ones conference papers, the dashed one a preprint.</figcaption></figure>
</section>
<div class="filters-wrap"><div class="wrap filters" role="search" aria-label="Filter publications">
<div class="f-row">
<label class="q"><span class="sr-only">Search publications</span><input id="q" type="search" placeholder="Search titles, venues, co-authors" autocomplete="off"></label>
<label class="sel"><span class="sr-only">Year</span><select id="year">{yopts}</select></label>
<div class="seg" id="kind" role="group" aria-label="Venue type">{kinds}</div>
<button type="button" class="ck" id="en" aria-pressed="false">English only</button>
</div>
<div class="f-row lines" id="line" role="group" aria-label="Research line">{chips}</div>
<p class="f-stat"><span id="count" aria-live="polite">{len(C.PUBS)} of {len(C.PUBS)}</span> <button type="button" id="reset" hidden>Clear filters</button></p>
</div></div>
<div class="wrap plist">
{groups}
<p class="empty" id="empty" hidden>No paper matches these filters. <button type="button" id="reset2">Clear filters</button></p>
</div>
'''
    return shell(C, ctx, out, 'Publications · Alexey Paznikov', f'All {len(C.PUBS)} publications, with search and filters.',
                 'publications.html', body, f'<script src="{ver(out, "pubs.js")}"></script>')


def render(C, out, ctx):
    for p in C.PUBS:
        p['line'] = line_of(p)
    (out / 'fonts').mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / 'fonts').iterdir():
        shutil.copy2(f, out / 'fonts' / f.name)
    for n in ('raisonne.css', 'raisonne.js', 'pubs.js'):
        shutil.copy2(ASSETS / n, out / n)
    shutil.copy2(HERE.parent / 'photo-480.webp', out / 'photo-480.webp')
    (out / 'index.html').write_text(home(C, ctx, out), encoding='utf-8')
    (out / 'publications.html').write_text(publications(C, ctx, out), encoding='utf-8')

"""homekit.py: helpers shared by the Overprint, Floorplan and Prism themes.

split() only cuts a citation into display pieces (authors, title, venue) whose concatenation is the original
text, so a theme can typeset the title first without retyping anything. The theme toggle is the same in every
theme: the system setting by default, an explicit choice stored in localStorage (inside try/catch)."""
import re

_TOK = re.compile(r'(?:[A-Z][A-Za-z\-]+),? ?(?:[A-Z]\.\s?){0,3}(?:[A-Z]\.)?(?:,\s*| and\s+|\s+)')


def split(text):
    """-> (authors, title, venue) with authors + title + venue == text, or None if the shape is not recognised."""
    pos = last = 0
    while True:
        m = _TOK.match(text, pos)
        if not m or not re.search(r'[A-Z]\.', m.group(0)):   # a token with no initial is the first title word
            break
        pos = last = m.end()
    if last == 0:
        return None
    yr = re.match(r'\d{4}\.\s*', text[last:])
    if yr:
        last += yr.end()
    authors, rest = text[:last], text[last:]
    if ' // ' in rest:
        k = rest.index(' // ')
    else:
        m = re.search(r'\.\s+(?=In\s)', rest) or re.search(r'\s(?=\(preprint\))', rest)
        if not m:
            return None
        k = m.start()
    title, venue = rest[:k], rest[k:]
    if authors + title + venue != text:
        return None
    return authors, title, venue


def venue_clean(v):
    """The venue without its leading separator (' // ' or '. '), for display; the separator is kept hidden."""
    m = re.match(r'^(\s*//\s*|\.\s+|\s+)', v)
    return (m.group(0), v[m.end():]) if m else ('', v)


HEAD_JS = ("<script>document.documentElement.classList.add('js');try{var t=localStorage.getItem('home-theme');"
           "if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")

TOGGLE_JS = '''<script>
(function(){var b=document.getElementById('theme');if(!b)return;var r=document.documentElement;
function eff(){var a=r.getAttribute('data-theme');if(a)return a;return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
function lab(){var d=eff()==='dark';b.setAttribute('aria-label',d?'Switch to light theme':'Switch to dark theme');b.setAttribute('aria-pressed',d?'true':'false')}
b.addEventListener('click',function(){var n=eff()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('home-theme',n)}catch(e){}lab()});
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',lab)}catch(e){}lab();
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true})});})();
</script>'''


def counts(C):
    k = lambda x: sum(p['kind'] == x for p in C.PUBS)
    return {'all': len(C.PUBS), 'journal': k('journal'), 'conference': k('conference'), 'preprint': k('preprint'),
            'en': sum(not p['ru'] for p in C.PUBS)}


# The address never appears raw in HTML: it is written as on the current site and turned into a mailto: by script.
MAIL_TEXT = 'apaznikov [at] gmail.com'
MAIL_JS = (r"<script>document.querySelectorAll('a[data-mail]').forEach(function(a){a.href='mailto:'+"
           r"a.getAttribute('data-mail').replace(' [at] ','\x40')})</script>")


def link(label, href, cls='', inner=None):
    """An <a> for a C.LINKS entry; the mailto: entry becomes the data-mail form."""
    c = f' class="{cls}"' if cls else ''
    body = inner if inner is not None else label
    if href == 'MAIL' or href.startswith('mailto:'):
        return f'<a{c} href="index.html#contact" data-mail="{MAIL_TEXT}">{body}</a>'
    return f'<a{c} href="{href}">{body}</a>'


# ---- Text the live (Blueprint) homepage carries outside content.py, shared here so the variants say the same thing.
LEDE_TAIL = ('At NUS I build compiler analyses for fast data-race detection and the LLVM toolchain for a '
             'capability-based RISC-V processor.')
ATC = 'https://doi.org/10.1145/3828523.3857050'


def now_items(C, short=False):
    """(date, html) for the "Now" block, as on the live homepage; short=True for a narrow block."""
    if short:
        return [('Dec 2026', f'Interactive courses: <a href="{C.NN_COURSE}">Compiling neural networks</a>, '
                             f'<a href="{C.GPU_COURSE}">GPU from the inside</a>, <a href="{C.TUTORIAL}">Memory Safety with Hardware Capabilities</a>.'),
                ('Nov 2026', f'<a href="{ATC}">Race-detection paper</a> at ACM SIGOPS ATC 2026.'),
                ('2024–', 'Compilers and data-race detection at NUS.')]
    return [
        ('Dec 2026', f'<a href="{C.NN_COURSE}">Compiling neural networks</a>: an interactive course on how compilers turn models into fast code.'),
        ('Dec 2026', f'<a href="{C.GPU_COURSE}">GPU from the inside</a>: an interactive course on how GPUs run programs.'),
        ('Dec 2026', f'<a href="{C.TUTORIAL}">Memory Safety with Hardware Capabilities</a>: an interactive tutorial with exercises and an auto-grader.'),
        ('Nov 2026', f'<a href="{ATC}">Instrumentation Optimization for Practical Dynamic Race Detection</a>, published in the proceedings of ACM SIGOPS ATC 2026.'),
        ('2024–', 'Compilers and data-race detection at NUS.'),
    ]


TUTORIAL_BLURB = ('How a capability processor enforces memory safety in hardware, in six chapters: buffer overflows, use '
                  'after free and pointers made from integers, recorded on an FPGA board and in QEMU and compared with '
                  'x86-64 and AddressSanitizer. Predict-first exercises, memory scenes, an in-browser emulator, labs and an '
                  'instructors\' page.')
GPU_BLURB = ('How a GPU runs a program, in fifteen chapters: warps and divergence, coalescing, shared memory, reduction, '
             'matrix multiply, tensor cores, fusion, the roofline, streams, FlashAttention, a compiler backend, data '
             'races, parallel patterns and many GPUs. Simulators, live WebGPU benches in the reader\'s browser and CUDA '
             'runs recorded on RTX 2080 Ti cards; exercises, programming assignments and an instructors\' page.')
NN_BLURB = ('How a model becomes fast code, in eighteen chapters: what a model asks of the hardware, graph capture, a toy compiler built on the page, graph '
            'passes, fusion, loop schedules, the polyhedral view, matmul on a CPU, MLIR, code generation, Triton on a GPU, '
            'autotuning, dynamic shapes and quantisation, attention, real compilers side by side, a workshop that extends the toy compiler, automatic differentiation as a graph '
            'transform, and serving language models. Live runs in the '
            'reader\'s browser beside recorded CPU, MLIR, PyTorch and Triton runs; exercises, labs and an instructors\' page.')


def courses(C):
    """(kicker, title, blurb, href, call to action, key) for the teaching cards, newest first like Now and Selected work.
    The live page has the same three cards, oldest first."""
    return [('Interactive course · 2026', 'Compiling neural networks', NN_BLURB, C.NN_COURSE, 'Open the course', 'nn'),
            ('Interactive course · 2026', 'GPU from the inside', GPU_BLURB, C.GPU_COURSE, 'Open the course', 'gpu'),
            ('Interactive tutorial · 2026', 'Memory Safety with Hardware Capabilities', TUTORIAL_BLURB, C.TUTORIAL, 'Open the tutorial', 'mem')]


SUPERVISION = 'More than 30 bachelor and master students, 3 PhD students.'
CONTACT = [('GitHub', 'https://github.com/apaznikov'), ('LinkedIn', 'https://www.linkedin.com/in/apaznikov/'),
           ('Google Scholar', 'https://scholar.google.com/citations?user=eRU91YoAAAAJ'),
           ('DBLP', 'https://dblp.org/pid/296/1351.html'), ('DBLP (second profile)', 'https://dblp.org/pid/272/7356.html'),
           ('ORCID', 'https://orcid.org/0000-0002-3735-6882'), ('Telegram blog (in Russian)', 'https://t.me/sysproghub')]


def contact_links(sep=' · '):
    return sep.join(f'<a href="{h}">{t}</a>' for t, h in CONTACT)


CV = 'Alexey-Paznikov-CV.pdf'

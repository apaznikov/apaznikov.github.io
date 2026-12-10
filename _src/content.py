"""content.py: the homepage's content. The long lists (publications, honours, committees, grants) are read from
_src/previous-site/index.html, a frozen copy of the old homepage, so nothing in them is retyped; the tables below hold
the rest. Add new publications to EXTRA_PUBS."""
import html
import re
from pathlib import Path
from types import SimpleNamespace

TUTORIAL = 'https://apaznikov.github.io/memory-safety-in-hardware/'


def esc(s):
    return html.escape(s, quote=True)


def text_lines(page):
    t = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', page, flags=re.S)
    t = re.sub(r'<(br|/p|/li|/h\d|/div|/tr)[^>]*>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n') if l.strip()]


L = []


def section(start, stops):
    i = max(k for k, l in enumerate(L) if l == start)
    j = min([k for k, l in enumerate(L) if k > i and any(l.startswith(s) for s in stops)] + [len(L)])
    return L[i + 1:j]


def pubs():
    out, kind = [], None
    for l in section('Journal Articles', ('Program Committees',)):
        if l in ('Journal Articles', 'Conference Proceedings'):
            kind = 'journal' if l.startswith('Journal') else 'conference'
            continue
        if kind is None:
            kind = 'journal'
        if len(l) < 40:
            continue
        y = re.findall(r'\b(20[0-2]\d)\b', l)
        out.append({'text': l, 'kind': kind, 'year': int(y[0]) if y else 0, 'ru': '(in Russian)' in l})
    # the J. Supercomputing paper is listed twice: as a 2020 journal entry (online first) and as the 2021 volume
    dup = [p for p in out if 'self-organized maps' in p['text']]
    if len(dup) == 2:
        out.remove(min(dup, key=lambda p: p['year']))
    # not yet published: left off until it is
    out = [p for p in out if 'Binomial Tree Broadcast' not in p['text']]
    # newer papers than the previous site's list, written in its style
    for t, k in EXTRA_PUBS:
        out.insert(0, {'text': t, 'kind': k, 'year': int(re.findall(r'\b(20[0-2]\d)\b', t)[0]), 'ru': False})
    for p in out:  # a journal paper the old list filed under conferences
        if 'The Journal of Supercomputing' in p['text']:
            p['kind'] = 'journal'
        if '(preprint)' in p['text']:  # not yet published: say so in the badge too
            p['kind'] = 'preprint'
    return out


EXTRA_PUBS = [
    ('Mohammed O. T., Paznikov A. A., Gorlatch S. Accelerating Neural Network Training Process on Multi-Core Machine Using OpenMP '
     '// 2022 III International Conference on Neural Networks and Neurotechnologies (NeuroNT). – IEEE, 2022. – P. 7-11.', 'conference'),
    ('Paznikov A., Schwarz M., Kogutenko A., Osipov Y., Mathur U. Instrumentation Optimization for Practical Dynamic Race Detection '
     '// Proceedings of the 2026 ACM SIGOPS Annual Technical Conference (ATC). – 2026. – P. 223-238. DOI: 10.1145/3828523.3857050.', 'conference'),
]


POSITIONS = [
    ('2024–', 'Senior Research Fellow', 'National University of Singapore',
     'LLVM analyses that make ThreadSanitizer up to 1.9× faster (ACM SIGOPS ATC 2026), parts under review upstream; the LLVM toolchain for Capstone, a RISC-V capability extension; WTC, an MLIR compiler for multithreading.'),
    ('2016–2024', 'Associate Professor & Senior Researcher', 'Saint Petersburg Electrotechnical University “LETI”',
     'Parallel programming, computer systems and performance engineering; LLVM data-layout passes; MPI RMA collectives and relaxed distributed data structures; scalable locks. Supervised more than 30 bachelor and master students and 3 PhD students.'),
    ('2021', 'Senior Research Engineer (part-time consultant)', 'Huawei', 'Data layout optimisation; LLVM-based static analysis.'),
    ('2011–2018', 'Research Scientist', 'Rzhanov Institute of Semiconductor Physics SB RAS',
     'Mapping MPI programs to distributed systems; decentralised scheduling for multiclusters and grids; collectives and profiling for Chapel.'),
    ('2009–2016', 'Associate Professor', 'Siberian State University of Telecommunications and Information Sciences',
     'Parallel computing, distributed systems, C++; designed and administered computer clusters.'),
    ('2011', 'Software Engineer (intern)', 'Intel', 'Interoperability of Intel ArBB, Cilk Plus and TBB.'),
]
WORK = [
    ('research', '2024–', 'Faster data-race detection', 'Static analyses in LLVM that remove ThreadSanitizer instrumentation from accesses that cannot race: up to 1.9× faster (ACM SIGOPS ATC 2026).', 'https://doi.org/10.1145/3828523.3857050', 'paper (DOI)'),
    ('code', '2025–', 'LLVM toolchain for Capstone', 'Instruction selection, Clang support and codegen passes for a RISC-V extension with hardware capabilities.', 'https://github.com/project-starch/llvm-capstone', 'github.com/project-starch/llvm-capstone'),
    ('code', '2026–', 'WTC: compiling concurrent queues', 'An MLIR dialect that proves how threads use each queue and lowers it to a specialised implementation.', 'https://github.com/focs-lab/wtc', 'github.com/focs-lab/wtc'),
    ('tutorial', '2026', 'Memory safety in hardware', 'Nine C bugs on four machines, every output recorded; exercises and a grader.', TUTORIAL, 'open the tutorial'),
    ('code', '2021–2023', 'Data layout optimisation in LLVM', 'Profile-guided structure splitting, peeling and field reordering.', None, None),
    ('code', '2022–2024', 'Collectives for MPI RMA', 'Collective operations in the one-sided communication model.', 'https://github.com/apaznikov/rmacoll', 'github.com/apaznikov/rmacoll'),
    ('code', '2018–2024', 'Relaxed distributed data structures', 'Queues and pools over MPI remote memory access.', 'https://github.com/apaznikov/mpi-relaxed', 'github.com/apaznikov/mpi-relaxed'),
    ('code', '2017–2021', 'Delegation-based locks', 'Remote core locking and its NUMA-aware variants.', None, None),
]
LINKS = [('Email', 'MAIL'), ('GitHub', 'https://github.com/apaznikov'),
         ('LinkedIn', 'https://www.linkedin.com/in/apaznikov/'), ('Google Scholar', 'https://scholar.google.com/citations?user=eRU91YoAAAAJ'), ('DBLP', 'https://dblp.org/pid/296/1351.html'), ('ORCID', 'https://orcid.org/0000-0002-3735-6882'), ('Telegram blog', 'https://t.me/sysproghub'),
         ('Publications', 'publications.html')]



# The current site writes the address as "apaznikov [at] gmail.com" (no raw address in the HTML); the previews keep
# that. MAIL_JS turns every a[data-mail] into a mailto: link in the browser; without JS it points at #contact.
MAIL = 'apaznikov [at] gmail.com'
MAIL_JS = ("<script>document.querySelectorAll('a[data-mail]').forEach(function(a){"
           "a.href='mailto:'+a.getAttribute('data-mail').replace(' [at] ','\\x40')})</script>")


def link(text, href, cls=''):
    c = f' class="{cls}"' if cls else ''
    if href == 'MAIL':
        return f'<a{c} href="index.html#contact" data-mail="{MAIL}">{esc(text)}</a>'
    return f'<a{c} href="{href}">{esc(text)}</a>'


def mark_self(t):
    e = esc(t)
    return re.sub(r'(Paznikov,? ?A\.?(?: ?A\.)?|Paznikov A\.A\.|PaznikovA\.)', r'<b>\1</b>', e)


def load(site):
    L[:] = text_lines((Path(site) / 'index.html').read_text(encoding='utf-8'))
    P = pubs()
    honors = [l for l in section('Honors & Awards', ('Selected Publications', 'Journal Articles')) if len(l) > 20]
    comm = [l for l in section('Program Committees & Journal Editorial Boards', ('Research Grants',)) if len(l) > 20]
    grants = [re.sub(r'^Principal investigator, ', '', l) for l in section('Research Grants', ('Attended', 'Schools')) if len(l) > 20]
    assert len(P) > 40 and honors and comm and grants, (len(P), len(honors), len(comm), len(grants))
    return SimpleNamespace(PUBS=P, HONORS=honors, COMMITTEES=comm, GRANTS=grants, POSITIONS=POSITIONS, WORK=WORK,
                           LINKS=LINKS, TUTORIAL=TUTORIAL, esc=esc, mark_self=mark_self,
                           MAIL=MAIL, MAIL_JS=MAIL_JS, link=link)

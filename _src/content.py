"""content.py: the homepage's content. The long lists (publications, honours, committees, grants) are read from
_src/previous-site/index.html, a frozen copy of the old homepage, so nothing in them is retyped; the tables below hold
the rest. Add new publications to EXTRA_PUBS, with a structured record in _src/pubs.py: the citations are rendered from
those records in IEEE style (pub_html, pub_parts), not from the old lines."""
import html
import re
from pathlib import Path
from types import SimpleNamespace

import pubs as bibdata   # the structured records, one per paper (not "pubs": content.pubs() is the parser below)

TUTORIAL = 'https://apaznikov.github.io/memory-safety-in-hardware/'
GPU_COURSE = 'https://apaznikov.github.io/gpu-from-the-inside/'
NN_COURSE = 'https://apaznikov.github.io/compiling-neural-networks/'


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
    # the old list has it as "2023 (accepted)"; it appeared in 2024 (Crossref, DOI 10.17223/19988605/66/10)
    for p in out:
        if p['text'].startswith('Paznikov A.A. Binomial Tree Broadcast'):
            p.update(text=BINOMIAL, year=2024, ru=True)
    # newer papers than the previous site's list, written in its style
    for t, k in EXTRA_PUBS:
        out.insert(0, {'text': t, 'kind': k, 'year': int(re.findall(r'\b(20[0-2]\d)\b', t)[0]), 'ru': False})
    for p in out:  # a journal paper the old list filed under conferences
        if 'The Journal of Supercomputing' in p['text']:
            p['kind'] = 'journal'
        if '(preprint)' in p['text']:  # not yet published: say so in the badge too
            p['kind'] = 'preprint'
    for p in out:
        p['url'], p['title'] = next(((u, ti) for k, u, ti in PUB_LINKS if p['text'].startswith(k)), (None, None))
    return out


BINOMIAL = ('Paznikov A.A. Binomial Tree Broadcast in Remote Memory Access Model // Tomsk state university journal of control '
            'and computer science, 2024. – N. 66 – pp. 97-107 (in Russian).')

# (start of the entry, link, title as the publisher has it). DOIs matched through Crossref by title and authors.
PUB_LINKS = [
    ('Paznikov A., Schwarz M., Kogutenko A., Osipov Y., Mathur U. Instrumentation Optimization f',
     'https://doi.org/10.1145/3828523.3857050', 'Instrumentation Optimization for Practical Dynamic Race Detection'),
    ('Mohammed O. T., Paznikov A. A., Gorlatch S. Accelerating Neural Network Training Process o',
     'https://doi.org/10.1109/neuront55429.2022.9805549', 'Accelerating Neural Network Training Process on Multi-Core Machine Using OpenMP'),
    ('Heidari S. M., Paznikov A.A. Multipurpose Cloud-Based Compiler Based on Microservice Archi',
     'https://doi.org/10.3390/sym14091818', 'Multipurpose Cloud-Based Compiler Based on Microservice Architecture and Container Orchestration'),
    ('Goncharenko E.A., Paznikov A. Analysis of the efficiency of atomic operations in multi-cor',
     'https://doi.org/10.17223/19988605/51/12', 'Analysis of the efficiency of atomic operations in multi-core shared-memory computer systems'),
    ('Paznikov A., Shichkina Y. Algorithms for Optimization of Processor and Memory Affinity for',
     'https://doi.org/10.3390/info9010021', 'Algorithms for Optimization of Processor and Memory Affinity for Remote Core Locking Synchronization in Multithreaded Applications'),
    ('Anenkov A., Paznikov A. Algorithms for Optimization of Concurrent Pool Based on Diffractin',
     'https://doi.org/10.17223/19988605/39/10', 'Algorithms of optimization of scalable thread-safe pool based on diffracting trees for multicore computing systems'),
    ('Paznikov A. Optimization of Remote Core Locking synchronization // Tomsk state university ',
     'https://doi.org/10.17223/19988605/38/8', 'Optimization method of remote core locking'),
    ('Paznikov, A.A. and Kurnosov, M.G., 2024. MPI task mapping for multi-cluster HPC systems. I',
     'https://doi.org/10.1051/e3sconf/202454803006', 'MPI task mapping for multi-cluster HPC systems'),
    ('Paznikov, A.A., Burachenko, A.V. and Abuelsoud, M.M., 2024. Decentralized lock-free distri',
     'https://doi.org/10.1051/e3sconf/202454803007', 'Decentralized lock-free distributed queue in MPI remote memory access model'),
    ('Kholod I., Rukavitsyn A., Paznikov A., Gorlatch S. Parallelization of the self-organized m',
     'https://doi.org/10.1007/s11227-020-03509-2', 'Parallelization of the self-organized maps algorithm for federated learning on distributed sources'),
    ('Mohammed O. T., Heidari M. S., Paznikov A. A. Optimizing regular computations based on neu',
     'https://doi.org/10.1016/j.procs.2021.04.221', 'Optimizing regular computations based on neural networks and Graph Traversal'),
    ('Paznikov A. A., Kupriyanov M. S. Adaptive MPI collective operations based on evaluations i',
     'https://doi.org/10.1016/j.procs.2021.04.208', 'Adaptive MPI collective operations based on evaluations in LogP model'),
    ('Mohammed O. T., Heidari M. S., Paznikov A. A. Mathematical Computations Based on a Pre-tra',
     'https://doi.org/10.1109/meco49872.2020.9134081', 'Mathematical Computations Based on a Pre-trained AI Model and Graph Traversal'),
    ('Paznikov A. A., Gurin A. V., Kupriyanov M. S. Implementation in Actor Model of Leaderless ',
     'https://doi.org/10.1109/meco49872.2020.9134220', 'Implementation in Actor Model of Leaderless Decentralized Atomic Broadcast'),
    ('Anenkov A. D., Paznikov A. A., Kupriyanov M. S. Scalable Concurrent Pools Based on Diffrac',
     'https://doi.org/10.1109/scm50615.2020.9198793', 'Scalable Concurrent Pools Based on Diffracting Trees'),
    ('Mohammed O. T. Heidari M. S., Paznikov A. A., Kupriyanov M. S. Towards Optimization of Big',
     'https://doi.org/10.1109/scm50615.2020.9198759', 'Towards Optimization of Big Numbers Computation through an AI Pre-trained Model and Graph Traversal'),
    ('Goncharenko E.A., Paznikov A.A., Tabakov A.V. Evaluating the performance of atomic operati',
     'https://doi.org/10.1088/1742-6596/1399/3/033107', 'Evaluating the performance of atomic operations on modern multicore systems'),
    ('Tabakov A.V., Paznikov A.A. Using relaxed concurrent data structures for contention minimi',
     'https://doi.org/10.1088/1742-6596/1399/3/033037', 'Using relaxed concurrent data structures for contention minimization in multithreaded MPI programs'),
    ('Paznikov A.A., Smirnov V.A., Omelnichenko A.R. Towards Efficient Implementation of Concurr',
     'https://doi.org/10.1109/fareastcon.2019.8934131', 'Towards Efficient Implementation of Concurrent Hash Tables and Search Trees Based on Software Transactional Memory'),
    ('PaznikovA., Anenkov A. Implementation and Analysis of Distributed Relaxed Concurrent Queue',
     'https://doi.org/10.1016/j.procs.2019.02.101', 'Implementation and Analysis of Distributed Relaxed Concurrent Queues in Remote Memory Access Model'),
    ('Tabakov A., Paznikov A. Algorithms for Optimization of Relaxed Concurrent Priority Queues ',
     'https://doi.org/10.1109/eiconrus.2019.8657105', 'Algorithms for Optimization of Relaxed Concurrent Priority Queues in Multicore Systems'),
    ('Goncharenko E. A., Paznikov A. A. Analysis of the Influence of Cache Coherence Mechanism P',
     'https://doi.org/10.1109/scm.2019.8903720', 'Analysis of the Influence of Cache Coherence Mechanism Performance on Atomic Operations in Multicore Computing Systems'),
    ('Tabakov A. V., Paznikov A. A. Modelling of Parallel Threads Synchronization in Hybrid MPI+',
     'https://doi.org/10.1109/scm.2019.8903806', 'Modelling of Parallel Threads Synchronization in Hybrid MPI + Threads Programs'),
    ('Anenkov A., Paznikov A., Kurnosov M. Algorithms for access localization to objects of scal',
     'https://doi.org/10.1109/apeie.2018.8545197', 'Algorithms for Access Localization to Objects of Scalable Concurrent Pools Based on Diffracting Trees in Multicore Computer Systems'),
    ('Pavskiy V., Pavskiy K., Paznikov A. Mathematical models and calculation of reliability ind',
     'https://doi.org/10.1109/apeie.2018.8546173', 'Mathematical Models and Calculation of Reliability Indices of Scalable Distributed Computer Systems Under Full Restoration'),
    ('Zharikov V., PaznikovA., Pavsky K., Pavsky V. Adaptive Barrier Algorithm in MPI Based on A',
     'https://doi.org/10.1109/fareastcon.2018.8602527', 'Adaptive Barrier Algorithm in MPI Based on Analytical Evaluations for Communication Time in the LogP Model of Parallel Computation'),
    ('Paznikov A., Pavsky K., Pavsky V., Kupriyanov M. Simulation of the algorithms for optimiza',
     'https://doi.org/10.1109/ctsys.2017.8109486', 'Simulation of the algorithms for optimization of remote core locking method for multicore computer systems'),
    ('Paznikov A., Kurnosov M., Kupriyanov M. Algorithms of collective operations for distribute',
     'https://doi.org/10.1109/ctsys.2017.8109473', 'Algorithms of collective operations for distributed arrays in partitioned global address space'),
    ('Paznikov A. Optimization of Thread Affinity and Memory Affinity for Remote Core Locking Sy',
     'https://doi.org/10.21595/vp.2017.18689', 'Optimization of thread affinity and memory affinity for remote core locking synchronization in multithreaded programs for multicore computer systems'),
    ('Pavsky V., Pavsky K., Paznikov A., Kupriyanov M. Mathematical Models and the Effectiveness',
     'https://doi.org/10.1109/scm.2017.7970628', 'Mathematical models and the effectiveness of functioning of scalable distributed computer systems with group and full restorations'),
    ('Kulagin I., Paznikov A., Kurnosov M. Heuristic Algorithms for Optimizing Array Operations ',
     'https://doi.org/10.1007/978-3-319-21909-7_39', 'Heuristic Algorithms for Optimizing Array Operations in Parallel PGAS-programs'),
    ('Kurnosov M., Paznikov A. Efficiency analysis of decentralized grid scheduling with job mig',
     'https://doi.org/10.1145/2448556.2448600', 'Efficiency analysis of decentralized grid scheduling with job migration and replication'),
    ('Paznikov A. Distributed relaxed queue in Remote Memory Access Model // Tomsk',
     'https://doi.org/10.17223/19988605/50/12', 'Distributed relaxed queue in Remote Memory Access Model'),
    ('Paznikov A.A. Binomial Tree Broadcast in Remote Memory Access Model',
     'https://doi.org/10.17223/19988605/66/10', 'Binomial Tree Broadcast in Remote Memory Access Model'),
    ('Paznikov, A.A., 2025. Towards Efficient Collectives for MPI Remote Memory Access',
     'publications/paznikov2024-rma-collective.pdf', 'Towards Efficient Collectives for MPI Remote Memory Access'),
]

# ---- IEEE reference style. Each paper's structured record (_src/pubs.py) is attached as p['bib']; the citation is
# rendered from it, never from the old line. Journal:  A. B. Author, C. Author, and D. Author, "Title," Journal, vol. X,
# no. Y, pp. a–b, Year, doi: ... .  Conference:  ..., "Title," in Proc. Conference, Year, pp. a–b, doi: ... .
DASH = '\u2013'
NOWRAP = '<span style="white-space:nowrap">{}</span>'


def _names(names, wrap):
    xs = [wrap(n) for n in names]
    if len(xs) <= 2:
        return ' and '.join(xs)
    return ', '.join(xs[:-1]) + ', and ' + xs[-1]


def _venue(r):
    """[(text, italic)] segments of everything after the title, joined by ', ' (the DOI and the full stop excluded)."""
    pages = None
    if 'pages' in r:
        pages = f'pp. {r["pages"].replace("-", DASH)}' if '-' in r['pages'] else f'p. {r["pages"]}'
    elif 'article' in r:
        pages = f'Art. no. {r["article"]}'
    vol = [f'vol. {r["volume"]}'] if 'volume' in r else []
    vol += [f'pt. {r["part"]}'] if 'part' in r else []
    if r['type'] == 'journal':
        segs = [(r['container'], True)] + [(s, False) for s in vol + ([f'no. {r["number"]}'] if 'number' in r else [])
                                           + ([pages] if pages else []) + [str(r['year'])]]
    elif r['type'] == 'conference':
        name = r['container'] if r.get('proc') is False else 'Proc. ' + r['container']
        segs = [(name, True)] + [(s, False) for s in ([r['series']] if 'series' in r else []) + vol
                                 + ([r['publisher']] if 'publisher' in r else []) + [str(r['year'])] + ([pages] if pages else [])]
    else:  # preprint
        segs = [('preprint', False), (str(r['year']), False)]
    if 'status' in r:
        segs.append((r['status'], False))
    if r.get('ru'):
        segs[-1] = (segs[-1][0] + ' (in Russian)', segs[-1][1])
    return segs


def _venue_text(r, italic=lambda s: s, e=lambda s: s):
    lead = 'in ' if r['type'] == 'conference' else ''
    v = lead + ', '.join(italic(e(s)) if it else e(s) for s, it in _venue(r))
    return v + (f', doi: {e(r["doi"])}.' if 'doi' in r else '.')


def cite_text(r):
    """The whole IEEE citation as plain text (search, review, data attributes)."""
    return f'{_names(r["authors"], str)}, \u201c{r["title"]},\u201d {_venue_text(r)}'


def pub_parts(p):
    """(authors html, title html, venue html) for the layouts that set the title first: the owner's name in bold, the
    title linked when the paper has a link (no quotes), the venue with the journal or proceedings name in italics."""
    r = p['bib']
    v = _venue_text(r, italic=lambda s: f'<i>{s}</i>', e=esc)
    # keep "vol. 9", "pp. 7–11" and a name's initials with its surname on one line; a style, not a no-break space, so
    # the text (search, copy) keeps ordinary spaces
    v = re.sub(r'\b((?:pp|p|vol|no|pt)\. \d+(?:' + DASH + r'\d+)?)', NOWRAP.format(r'\1'), v)
    return _names(r['authors'], lambda n: NOWRAP.format(mark_self(n))), title_html(p, r['title']), v


def pub_html(p):
    """The whole citation in IEEE style: the owner's name in bold, the title linked to the paper when it has a link."""
    a, t, v = pub_parts(p)
    return f'{a}, \u201c{t},\u201d {v}'


def title_html(p, title):
    """A title shown on its own (the split layouts), linked when the paper has a link."""
    return f'<a href="{esc(p["url"])}">{esc(title)}</a>' if p.get('url') else esc(title)


def attach_bib(P):
    """Give every paper its record from pubs.py (matched by the original line, exactly one each) and its citation."""
    recs = {}
    for r in bibdata.PUBS:
        assert r['src'] not in recs, 'two records for one line: ' + r['src'][:80]
        recs[r['src']] = r
    for p in P:
        r = recs.pop(p['text'], None)
        assert r is not None, 'no record in _src/pubs.py for: ' + p['text'][:90]
        u = p.get('url') or ''
        doi = u[len('https://doi.org/'):] if u.startswith('https://doi.org/') else None
        assert r.get('doi') == doi, ('the record\'s DOI differs from the link', r.get('doi'), doi, r['src'][:60])
        p['bib'], p['cite'] = r, cite_text(r)
        p['cite_authors'], p['cite_venue'] = _names(r['authors'], str), _venue_text(r)
    assert not recs, 'records in _src/pubs.py match no paper: ' + '; '.join(k[:60] for k in recs)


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
    ('tutorial', '2026', 'Compiling neural networks', 'Sixteen chapters from graph capture to Triton, with a toy compiler running on every page beside recorded MLIR, PyTorch and Triton runs.', NN_COURSE, 'open the course'),
    ('tutorial', '2026', 'GPU from the inside', 'Thirteen chapters from warps to FlashAttention: simulators, live WebGPU benches, runs recorded on an RTX 2080 Ti.', GPU_COURSE, 'open the course'),
    ('tutorial', '2026', 'Memory Safety with Hardware Capabilities', 'Ten C programs on four machines, every output recorded; predict-first exercises, labs and an in-browser emulator.', TUTORIAL, 'open the tutorial'),
    ('code', '2021–2023', 'Data layout optimisation in LLVM', 'Profile-guided structure splitting, peeling and field reordering.', None, None),
    ('code', '2022–2024', 'Collectives for MPI RMA', 'Collective operations in the one-sided communication model.', 'https://github.com/apaznikov/rmacoll', 'github.com/apaznikov/rmacoll'),
    ('code', '2018–2024', 'Relaxed distributed data structures', 'Queues and pools over MPI remote memory access.', 'https://github.com/apaznikov/mpi-relaxed', 'github.com/apaznikov/mpi-relaxed'),
    ('code', '2017–2021', 'Delegation-based locks', 'Remote core locking and its NUMA-aware variants.', None, None),
]
LINKS = [('Email', 'MAIL'), ('CV (PDF)', 'Alexey-Paznikov-CV.pdf'), ('GitHub', 'https://github.com/apaznikov'),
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
    return re.sub(r'(A\. (?:A\. )?Paznikov|Paznikov,? ?A\.?(?: ?A\.)?|Paznikov A\.A\.|PaznikovA\.)', r'<b>\1</b>', e)


def load(site):
    L[:] = text_lines((Path(site) / 'index.html').read_text(encoding='utf-8'))
    P = pubs()
    attach_bib(P)
    honors = [l for l in section('Honors & Awards', ('Selected Publications', 'Journal Articles')) if len(l) > 20]
    comm = [l for l in section('Program Committees & Journal Editorial Boards', ('Research Grants',)) if len(l) > 20]
    grants = [re.sub(r'^Principal investigator, ', '', l) for l in section('Research Grants', ('Attended', 'Schools')) if len(l) > 20]
    assert len(P) > 40 and honors and comm and grants, (len(P), len(honors), len(comm), len(grants))
    return SimpleNamespace(PUBS=P, HONORS=honors, COMMITTEES=comm, GRANTS=grants, POSITIONS=POSITIONS, WORK=WORK,
                           LINKS=LINKS, TUTORIAL=TUTORIAL, GPU_COURSE=GPU_COURSE, NN_COURSE=NN_COURSE, esc=esc, mark_self=mark_self,
                           MAIL=MAIL, MAIL_JS=MAIL_JS, link=link, pub_html=pub_html, pub_parts=pub_parts,
                           title_html=title_html, cite_text=cite_text)

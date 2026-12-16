#!/usr/bin/env python3
"""build.py: regenerate the homepage and its design variants.

    python3 _src/build.py

Content: _src/content.py (plus the text the variants share with the live page, in _src/homekit.py).
Design: one theme_<key>.py per design, with its assets in _src/<key>/. Jekyll does not publish _src/.

    index.html, publications.html, home.css, pubs.js   the live homepage, in the Monograph C2 design (since 2026-12-16)
    teaching/                                           the live Teaching page, in the Teaching (index) design
    preview/                                            every design variant, with a banner linking them all; Blueprint
                                                        at preview/ itself, the others at preview/<key>/. noindex.
"""
import html
import importlib
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import content  # noqa: E402

LIVE = 'monograph-c2'  # Blueprint was live until 2026-12-16, Monograph C until later that day; both stay in preview/
# (key, label); the order of the banner. The first one lives at preview/ itself.
VARIANTS = [('blueprint', 'Blueprint'), ('monograph-a', 'Monograph A'), ('monograph', 'Monograph B'), ('monograph-c', 'Monograph C'), ('monograph-c2', 'Monograph C2'), ('field', 'Field'), ('folio', 'Folio'), ('axis', 'Axis'), ('teaching-programme', 'Teaching (programme)'), ('teaching-index', 'Teaching (index)'), ('monograph-d', 'Monograph D'), ('raisonne', 'Raisonné'), ('bill', 'Bill'), ('stack', 'Stack'), ('trace', 'Trace'),
            ('addrspace', 'Address space'), ('mosaic', 'Mosaic'), ('feature', 'Feature')]
# a variant rendered by another variant's theme module (the theme reads ctx.key)
MODULES = {'monograph-a': 'monograph', 'monograph-c': 'monograph', 'monograph-d': 'monograph_d', 'monograph-c2': 'monograph_c2', 'teaching-programme': 'teaching_programme', 'teaching-index': 'teaching_index'}
NOINDEX = '<meta name="robots" content="noindex">'
# files of the site root that pages link to relatively; a preview page sits one or two levels below
ROOT_LINKS = ('href="Alexey-Paznikov-CV.pdf"', 'href="publications/')


def banner(key, depth):
    root = '../' * depth          # from this variant's directory back to preview/
    links = ' '.join(f'<a href="{root}{"" if i == 0 else k + "/"}index.html"{" aria-current=\"page\"" if k == key else ""}>'
                     f'{html.escape(label)}</a>' for i, (k, label) in enumerate(VARIANTS))
    return (f'<div class="preview-banner" role="note"><span>Design variants of this homepage:</span> '
            f'<span class="variants">{links}</span> <span>· <a href="{root}../index.html">live site</a></span></div>')


def fix_preview(dest, up):
    for f in dest.glob('*.html'):
        t = f.read_text(encoding='utf-8')
        assert t.count('<meta charset="utf-8">') == 1, f
        t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + NOINDEX)
        for a in ROOT_LINKS:
            t = t.replace(a, a.replace('href="', 'href="' + up))
        f.write_text(t, encoding='utf-8')


def main():
    C = content.load(HERE / 'previous-site')
    importlib.import_module('theme_' + MODULES.get(LIVE, LIVE)).render(C, ROOT, SimpleNamespace(key=LIVE, banner='', up=''))
    print(f'{LIVE:10s} -> site root (live)')
    # the Teaching sub-site, live at /teaching/ in the "index" design (the owner's choice, 2026-12-16)
    teach = ROOT / 'teaching'
    if teach.exists():
        shutil.rmtree(teach)
    teach.mkdir()
    importlib.import_module('theme_teaching_index').render(C, teach, SimpleNamespace(key='teaching', banner='', up='../'))
    print('teaching   -> teaching/ (live)')
    out = ROOT / 'preview'
    if out.exists():
        shutil.rmtree(out)
    for i, (key, _) in enumerate(VARIANTS):
        depth = 0 if i == 0 else 1
        dest = out if i == 0 else out / key
        dest.mkdir(parents=True, exist_ok=True)
        up = '../' * (depth + 1)
        if key == 'blueprint':  # Blueprint expects its fonts and the photo beside it
            shutil.copytree(HERE / 'blueprint' / 'fonts', dest / 'fonts')
            shutil.copy2(ROOT / 'photo-480.webp', dest / 'photo-480.webp')
        importlib.import_module('theme_' + MODULES.get(key, key)).render(C, dest, SimpleNamespace(key=key, banner=banner(key, depth), up=up))
        if key == 'blueprint':
            with open(dest / 'home.css', 'a', encoding='utf-8') as f:
                f.write((HERE / 'blueprint' / 'preview-banner.css').read_text(encoding='utf-8'))
        fix_preview(dest, up)
        print(f'{key:10s} -> preview/{"" if i == 0 else key + "/"}')
    print(f'{len(C.PUBS)} publications, {len(C.GRANTS)} grants, {len(C.COMMITTEES)} committees, {len(C.HONORS)} honours')


main()

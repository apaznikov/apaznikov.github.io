#!/usr/bin/env python3
"""build_home.py SITE_DIR OUT_DIR: the design previews of the personal homepage.

Content comes from content.py, which reads the CURRENT site's index.html for its lists (publications, honours,
committees, grants), so nothing in them is retyped. Each design is a theme_<key>.py module with
render(C, out, ctx); they share the content and differ only in design. The first variant is written to OUT_DIR
itself (the /preview/ URL already shared), every other one to OUT_DIR/<key>/. A banner on every page links all
variants and the current site.
"""
import html
import importlib
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content  # noqa: E402

# (key, label). Order is the order in the banner; the first one lives at the preview root.
VARIANTS = [('blueprint', 'Blueprint'), ('monograph', 'Monograph'), ('overprint', 'Overprint'), ('floorplan', 'Floorplan'), ('prism', 'Prism')]


def banner(key, depth):
    root = '../' * depth          # from this variant's directory back to /preview/
    links = []
    for k, label in VARIANTS:
        href = root + ('' if k == VARIANTS[0][0] else k + '/') + 'index.html'
        cur = ' aria-current="page"' if k == key else ''
        links.append(f'<a href="{href}"{cur}>{html.escape(label)}</a>')
    return (f'<div class="preview-banner" role="note"><span>Preview of a redesigned homepage · design:</span> '
            f'<span class="variants">{" ".join(links)}</span> <span>· <a href="{root}../index.html">current site</a></span></div>')


def main():
    site, out = Path(sys.argv[1]), Path(sys.argv[2])
    C = content.load(site)
    for i, (key, _) in enumerate(VARIANTS):
        depth = 0 if i == 0 else 1
        dest = out if i == 0 else out / key
        dest.mkdir(parents=True, exist_ok=True)
        ctx = SimpleNamespace(key=key, banner=banner(key, depth), up='../' * (depth + 1))
        importlib.import_module('theme_' + key).render(C, dest, ctx)
        print(f'{key:10s} -> {dest}')
    src = out / '_src'
    if src.exists():
        shutil.rmtree(src)
    shutil.copytree(HERE, src, ignore=shutil.ignore_patterns('__pycache__', '*.webp', 'fonts', '*.woff2'))
    print(f'{len(C.PUBS)} publications, {len(C.GRANTS)} grants, {len(C.COMMITTEES)} committees, {len(C.HONORS)} honours')


main()

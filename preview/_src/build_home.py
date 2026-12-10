#!/usr/bin/env python3
"""build_home.py SITE_REPO: the personal homepage and its design variants.

Content comes from content.py, which reads the PREVIOUS site, kept unchanged at SITE_REPO/backup/index.html, for its
lists (publications, honours, committees, grants), so nothing in them is retyped. Each design is a theme_<key>.py
module with render(C, out, ctx); they share the content and differ only in design.

    SITE_REPO/                  the live homepage: the LIVE design (Blueprint), no banner
    SITE_REPO/preview/          every variant; the first at preview/ itself (the URL already shared), the others at
                                preview/<key>/, each with a banner linking all variants, the live site and the backup
    SITE_REPO/backup/           the previous homepage, never written by this script
Preview pages carry noindex, so search engines index only the live page.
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

LIVE = 'blueprint'
# (key, label). Order is the order in the banner; the first one lives at the preview root.
VARIANTS = [('blueprint', 'Blueprint'), ('monograph', 'Monograph'), ('overprint', 'Overprint'), ('floorplan', 'Floorplan'), ('prism', 'Prism')]


def banner(key, depth):
    root = '../' * depth          # from this variant's directory back to /preview/
    links = []
    for k, label in VARIANTS:
        href = root + ('' if k == VARIANTS[0][0] else k + '/') + 'index.html'
        cur = ' aria-current="page"' if k == key else ''
        links.append(f'<a href="{href}"{cur}>{html.escape(label)}</a>')
    return (f'<div class="preview-banner" role="note"><span>Design variants of this homepage:</span> '
            f'<span class="variants">{" ".join(links)}</span> <span>· <a href="{root}../index.html">live site</a> · '
            f'<a href="{root}../backup/index.html">previous site</a></span></div>')


NOINDEX = '<meta name="robots" content="noindex">'


def noindex(dest):
    for f in dest.glob('*.html'):
        t = f.read_text(encoding='utf-8')
        if NOINDEX not in t:
            assert t.count('<meta charset="utf-8">') == 1, f
            f.write_text(t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + NOINDEX), encoding='utf-8')


def main():
    repo = Path(sys.argv[1])
    C = content.load(repo / 'backup')
    importlib.import_module('theme_' + LIVE).render(C, repo, SimpleNamespace(key=LIVE, banner='', up=''))
    print(f'{LIVE:10s} -> {repo} (live)')
    out = repo / 'preview'
    for i, (key, _) in enumerate(VARIANTS):
        depth = 0 if i == 0 else 1
        dest = out if i == 0 else out / key
        dest.mkdir(parents=True, exist_ok=True)
        ctx = SimpleNamespace(key=key, banner=banner(key, depth), up='../' * (depth + 1))
        importlib.import_module('theme_' + key).render(C, dest, ctx)
        noindex(dest)
        print(f'{key:10s} -> {dest}')
    src = out / '_src'
    if src.exists():
        shutil.rmtree(src)
    shutil.copytree(HERE, src, ignore=shutil.ignore_patterns('__pycache__', '*.webp', 'fonts', '*.woff2'))
    print(f'{len(C.PUBS)} publications, {len(C.GRANTS)} grants, {len(C.COMMITTEES)} committees, {len(C.HONORS)} honours')

main()

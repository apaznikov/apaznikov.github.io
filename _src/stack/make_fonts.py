#!/usr/bin/env python3
"""make_fonts.py: subset the three OFL variable fonts of the Stack design into _src/stack/fonts/.

    make_fonts.py <dir with the upstream TTFs> <built page> [<built page> ...]

Upstream files (google/fonts, ofl/): SofiaSansExtraCondensed[wght].ttf, SofiaSans[wght].ttf, Literata[opsz,wght].ttf.
The glyph set is printable ASCII plus every character the built pages use; the weight axes are limited to the range the
stylesheet asks for, Literata's optical size is pinned, and the name table keeps IDs 0, 1, 2, 4, 6, 13 and 14 only."""
import html
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).resolve().parent / 'fonts'
FONTS = [('SofiaSansExtraCondensed[wght].ttf', 'sofia-xcond.woff2', {'wght': (500, 950)}),
         ('SofiaSans[wght].ttf', 'sofia.woff2', {'wght': (400, 700)}),
         ('Literata[opsz,wght].ttf', 'literata.woff2', {'opsz': 16, 'wght': (400, 600)})]
KEEP = [0, 1, 2, 4, 6, 13, 14]


def chars(pages):
    s = set(chr(c) for c in range(0x20, 0x7f))
    for p in pages:
        t = Path(p).read_text(encoding='utf-8')
        t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
        s |= set(html.unescape(re.sub(r'<[^>]+>', ' ', t)))
        s |= set(html.unescape(' '.join(re.findall(r'(?:aria-label|placeholder|alt|title)="([^"]*)"', t))))
    s |= set('·–—’“”×№…')
    return ''.join(sorted(c for c in s if c.isprintable()))


def main():
    src, pages = Path(sys.argv[1]), sys.argv[2:]
    text = chars(pages)
    OUT.mkdir(exist_ok=True)
    for name, out, axes in FONTS:
        f = TTFont(src / name, lazy=False)
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = ['kern', 'liga', 'calt', 'tnum', 'lnum', 'case', 'ccmp', 'locl', 'mark', 'mkmk']
        opts.name_IDs = KEEP
        opts.name_languages = [0x409]
        opts.notdef_outline = True
        opts.hinting = False
        opts.desubroutinize = True
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(f)
        f = instancer.instantiateVariableFont(f, axes)
        f['name'].names = [n for n in f['name'].names if n.nameID in KEEP]
        subset.save_font(f, OUT / out, opts)
        print(f'{out:20s} {(OUT / out).stat().st_size:7d} bytes')
    print(f'{len(text)} characters')


main()

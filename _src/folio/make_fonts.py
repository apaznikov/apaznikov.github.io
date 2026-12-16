#!/usr/bin/env python3
"""make_fonts.py: subset the OFL text face of the Folio design into _src/folio/fonts/.

    make_fonts.py <dir with the upstream TTFs> <built page> [<built page> ...]

Upstream files (google/fonts, ofl/alegreya/): Alegreya[wght].ttf and Alegreya-Italic[wght].ttf. The glyph set is
printable ASCII plus every character the built pages use, with their small capitals and old-style figures kept
(smcp, c2sc, onum); the roman keeps weights 400-600, the italic is a static 400. The family is renamed and the name
table keeps IDs 0, 1, 2, 4, 6, 13 and 14 only."""
import html
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).resolve().parent / 'fonts'
FONTS = [('Alegreya[wght].ttf', 'folio-text.woff2', {'wght': (400, 600)}, 'Regular'),
         ('Alegreya-Italic[wght].ttf', 'folio-italic.woff2', {'wght': 400}, 'Italic')]
KEEP = [0, 1, 2, 4, 6, 13, 14]
FAMILY = 'Folio Text'


def chars(pages):
    s = set(chr(c) for c in range(0x20, 0x7f))
    for p in pages:
        t = Path(p).read_text(encoding='utf-8')
        t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
        s |= set(html.unescape(re.sub(r'<[^>]+>', ' ', t)))
        s |= set(html.unescape(' '.join(re.findall(r'(?:aria-label|placeholder|alt|title)="([^"]*)"', t))))
    s |= set('·–—‘’“”×…→  ')
    return ''.join(sorted(c for c in s if c.isprintable() or c in '  '))


def main():
    src, pages = Path(sys.argv[1]), sys.argv[2:]
    text = chars(pages)
    OUT.mkdir(exist_ok=True)
    for name, out, axes, style in FONTS:
        f = TTFont(src / name, lazy=False)
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = ['kern', 'liga', 'calt', 'smcp', 'c2sc', 'onum', 'lnum', 'pnum', 'tnum', 'case',
                                'ccmp', 'locl', 'mark', 'mkmk']
        opts.name_IDs = KEEP
        opts.name_languages = [0x409]
        opts.notdef_outline = True
        opts.hinting = False
        opts.desubroutinize = True
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(f)
        f = instancer.instantiateVariableFont(f, axes)
        nm = f['name']
        nm.names = [n for n in nm.names if n.nameID in KEEP]
        full = FAMILY if style == 'Regular' else f'{FAMILY} {style}'
        for nid, val in ((1, FAMILY), (2, style), (4, full), (6, full.replace(' ', '-'))):
            nm.setName(val, nid, 3, 1, 0x409)
        nm.names = [n for n in nm.names if n.platformID == 3]
        subset.save_font(f, OUT / out, opts)
        print(f'{out:20s} {(OUT / out).stat().st_size:7d} bytes')
    print(f'{len(text)} characters')


main()

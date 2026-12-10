#!/usr/bin/env python3
"""build.py: regenerate index.html, publications.html, home.css and pubs.js in the site root.

    python3 _src/build.py

Content: _src/content.py. Design: _src/theme_blueprint.py and _src/blueprint/. Jekyll does not publish _src/."""
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content  # noqa: E402
import theme_blueprint  # noqa: E402

C = content.load(HERE / 'previous-site')
theme_blueprint.render(C, HERE.parent, SimpleNamespace(key='blueprint', banner='', up=''))
print('built', len(C.PUBS), 'publications')

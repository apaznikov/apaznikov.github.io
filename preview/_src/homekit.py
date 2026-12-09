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
    j = sum(p['kind'] == 'journal' for p in C.PUBS)
    return {'all': len(C.PUBS), 'journal': j, 'conference': len(C.PUBS) - j, 'en': sum(not p['ru'] for p in C.PUBS)}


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

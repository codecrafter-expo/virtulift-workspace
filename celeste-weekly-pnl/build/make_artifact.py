# -*- coding: utf-8 -*-
"""Inline the built dashboard into ONE pure-ASCII HTML file for Artifact publishing.

Why pure ASCII: the Artifact wrapper owns <head>, so the page cannot declare
<meta charset>. Any host that serves the file without an explicit charset would
mis-decode the typographic characters (em dash, minus sign, trademark) into
mojibake. Escaping them to \\uXXXX (JS) and \\XXXX (CSS) makes the render
independent of the transport charset.
"""
import re, os, io

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASH = os.path.join(HERE, 'dashboard')
DIST = os.path.join(DASH, 'dist')

dist_html = open(os.path.join(DIST, 'index.html'), encoding='utf-8').read()
src_html = open(os.path.join(DASH, 'index.html'), encoding='utf-8').read()

css = ''.join(
    open(os.path.join(DIST, m.lstrip('./')), encoding='utf-8').read()
    for m in re.findall(r'href="([^"]+\.css)"', dist_html)
)
js = ''.join(
    open(os.path.join(DIST, m.lstrip('./')), encoding='utf-8').read()
    for m in re.findall(r'src="([^"]+\.js)"', dist_html)
)

print('non-ascii chars  CSS: %d   JS: %d' % (
    sum(1 for c in css if ord(c) > 127), sum(1 for c in js if ord(c) > 127)))

# \uXXXX is a valid escape inside JS string, template and regex literals, and the
# characters present here (typographic dashes/quotes/symbols) only ever occur in
# string data, never in identifiers.
js_esc = ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in js)
# CSS uses a different escape form: backslash + hex + trailing space.
css_esc = ''.join(c if ord(c) < 128 else '\\%04X ' % ord(c) for c in css)

fonts = re.findall(r'<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*>', src_html)

out = io.StringIO()
out.write('<title>Celeste Weekly P&amp;L</title>\n')
for f in fonts:
    out.write(f.strip() + '\n')
out.write('<style>\n' + css_esc + '\n</style>\n')
out.write('<div id="root"></div>\n')
out.write('<script type="module">\n' + js_esc + '\n</script>\n')

s = out.getvalue()
bad = [(i, c) for i, c in enumerate(s) if ord(c) > 127]
assert not bad, 'non-ascii survived at %r' % bad[:5]

path = os.path.join(DASH, 'artifact.html')
open(path, 'w', encoding='ascii', newline='\n').write(s)
print('google-font links inlined:', len(fonts))
print('artifact.html is PURE ASCII: %d bytes' % os.path.getsize(path))

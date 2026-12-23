#!/usr/bin/env python3
"""Builds the Claude artifact copy of LO-FI.FM from index.html.

Run after changing index.html:   python3 make-artifact.py
Output:                          "artifact import for claude/lofi-fm-artifact.html"

Claude artifacts run in a locked-down frame: no other files, no service worker, no pop-ups, no plain downloads.
The app already has in-page versions of those features; this script switches them on and packs everything into one ASCII file.
"""
import base64, pathlib, re

here = pathlib.Path(__file__).resolve().parent
src = (here / 'index.html').read_text(encoding='utf-8')

def once(text, old, new):
    assert text.count(old) == 1, f'expected exactly one: {old!r}, found {text.count(old)}'
    return text.replace(old, new)

title = re.search(r'<title>(.*?)</title>', src, re.S)[1]
css = re.search(r'<style>(.*?)</style>', src, re.S)[1]
body = re.search(r'<body>(.*?)<script>', src, re.S)[1]
js = re.search(r'<script>(.*?)</script>', src, re.S)[1]

js = once(js, 'const ARTIFACT = false;', 'const ARTIFACT = true; ')
icon = base64.b64encode((here / 'icons' / 'icon-192.png').read_bytes()).decode()
js = once(js, "const ARTWORK = 'icons/icon-192.png';", f"const ARTWORK = 'data:image/png;base64,{icon}';")
css += """
  /* artifact: one dark look in every Claude theme, with room at the sides */
  :root { color-scheme: dark; }
  html { background: #0c0911; }
  body { padding-left: max(16px, env(safe-area-inset-left, 0px)) !important; padding-right: max(16px, env(safe-area-inset-right, 0px)) !important; }
"""
css = ''.join(ch if ord(ch) < 128 else '-' for ch in css)
to_js = lambda s: ''.join(ch if ord(ch) < 128 else ''.join('\\u%04x' % int.from_bytes(ch.encode('utf-16-be')[i:i + 2], 'big') for i in range(0, len(ch.encode('utf-16-be')), 2)) for ch in s)
to_html = lambda s: ''.join(ch if ord(ch) < 128 else f'&#{ord(ch)};' for ch in s)
# what Claude's search shows for this page: what it is and what you do in it, under 600 characters, no names of people
SEARCH = 'LO-FI.FM is a pixel-art lo-fi radio that makes up its own music live on the page. Pick one of 17 stations, each a small room with its own sound, and Pip the penguin dances along while friends drop by to play solos and harmonies. It has a DJ booth, a mixer, a studio keyboard with a beat grid, stickers to find and a record crate for saved songs. A cozy generative music toy: part lofi beats player, part virtual pet.'
page = f'<title>{to_html(title)}</title>\n<meta name="claude:search" content="{SEARCH}">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<style>{css}</style>\n{to_html(body).strip()}\n<script>{to_js(js)}</script>\n'

problems = [p for p in (r'\bconfirm\(', r'\bprompt\(', r'\balert\(', r'<link\b', r'<iframe\b', r'src="http', r'manifest\.webmanifest') if re.search(p, page)]
assert not problems, f'not allowed in an artifact: {problems}'
page.encode('ascii')
out = here / 'artifact import for claude' / 'lofi-fm-artifact.html'
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding='ascii')
print(f'{out}  ({len(page) / 1024:.0f} KB)')

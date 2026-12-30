#!/usr/bin/env python3
"""Writes docs/index.html (French) and docs/en/index.html (English).

Run:  python3 web/build.py   (Python 3 only, nothing to install)
Texts are in web/texts/*.json. The last text of each screenshot is its description for
screen readers; it is not shown. Styles, script and fonts live in docs/ and are edited there.
Screenshots are copied from screenshots/ (one folder per language and theme) to docs/img/. One that does not exist yet shows as a
placeholder: add the file under the name this script prints, run it again, and it appears.
"""
import hashlib
import html
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
R = "https://github.com/jerome-jouvie/pupitre"
L = R + "/releases/latest"
P = "https://www.patreon.com/c/jerome_jouvie"
S = "https://jerome-jouvie.github.io/pupitre/"
# On a phone captures are cropped to a square: which part to keep (default: 38% 0)
POS = {"05-recherche": "100% 0", "20-audiotheque-metadonnees-lot": "100% 0", "21-audiotheque-album-edition": "100% 0", "02-partotheque-details": "100% 0"}
MISSING = set()


def asset(name):
    """File name with a mark that changes with its content, so browsers never keep an old copy."""
    return f"{name}?v={hashlib.sha256((DOCS / name).read_bytes()).hexdigest()[:8]}"


def page(t):
  q=lambda s:html.escape(s)
  def shot(n,c):
    """The screenshot in the light and the dark theme, or a placeholder while a file is missing."""
    pictures=[]
    for theme,folder in (("light",t["screenshots"]),("dark",t["screenshots_dark"])):
      src=HERE.parent/"screenshots"/folder/f"{n}.webp"
      if not src.exists():
        MISSING.add(str(src.relative_to(HERE.parent)))
        return f'<div class="soon" role="img" aria-label="{q(c)}. {q(t["placeholder"])}">{q(t["placeholder"])}</div>'
      dst=DOCS/"img"/t["lang"]/theme/src.name
      dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
      pictures.append((theme,f'{t["images"]}{theme}/{src.name}'))
    # Lazy pictures: the one the theme hides is never downloaded.
    imgs="".join(f'<img class="{theme}" src="{s}" width="1400" height="875" alt="{q(c)}" loading="lazy">' for theme,s in pictures)
    return f'<a href="{pictures[0][1]}">{imgs}</a>'
  def series(k,kind):
    """All the screenshots of a section, one at a time: site.js makes them advance and loop.
    A fourth value of a view is the crop of that picture alone, instead of the section's."""
    fs="".join(f'\n      <figure class="{(own or [kind])[0]}" style="--p:{POS.get(n,"38% 0")}"><h3>{q(a)}</h3>{shot(n,c)}</figure>' for a,n,c,*own in t[k])
    return f'<div class="series" tabindex="0" role="group" aria-label="{q(t[k.replace("_views","_title")])}">{fs}\n    </div>'
  menu="\n  ".join(f'<a href="#{i}">{q(a)}</a>' for i,a in t["menu"])
  three=lambda k:'<div class="three">\n'+"\n".join(f"      <div><h3>{q(a)}</h3><p>{q(b)}</p></div>" for a,b in t[k])+"\n    </div>"
  def os(n,p,b,f,l): return f'<div><h3>{t[n]}</h3><p>{t[p]}</p><a class="btn" data-f="{f}" href="{L}">{q(t[b])}</a>\n        <ul>'+"".join(f'<li><a data-f="{k}" href="{L}">{q(x)}</a></li>' for k,x in t[l])+'</ul></div>'
  return f'''<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{q(t['page_title'])}</title>
<meta name="description" content="{q(t['description'])}">
<link rel="canonical" href="{t['url']}">
<link rel="alternate" hreflang="fr" href="{S}">
<link rel="alternate" hreflang="en" href="{S}en/">
<meta property="og:type" content="website">
<meta property="og:title" content="{q(t['page_title'])}">
<meta property="og:description" content="{q(t['description'])}">
<meta property="og:url" content="{t['url']}">
<meta property="og:image" content="{S}img/partage-{t['lang']}.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#465a9c" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1a1c21" media="(prefers-color-scheme: dark)">
<script>try{{const c=localStorage.getItem('theme');if(c)document.documentElement.dataset.theme=c}}catch(e){{}}</script>
<link rel="icon" href="{t['root']}icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{t['root']}{asset("style.css")}">
</head>
<body data-ver="{t['version']}">
<header class="top">
  <div class="wrap">
    <nav>
      <span class="home"><img src="{t['root']}icon.svg" alt="" width="34" height="34">Pupitre</span>
      <a class="sec" href="#telecharger">{t['nav_download']}</a>
      <button class="theme" type="button" hidden aria-label="{q(t['theme_dark'])}" title="{q(t['theme_dark'])}" data-light="{q(t['theme_light'])}" data-dark="{q(t['theme_dark'])}"><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
      <a href="{t['other_page']}" hreflang="{t['other_lang']}" lang="{t['other_lang']}" aria-label="{q(t['other_language'])}" title="{q(t['other_language'])}">{t['other_lang'].upper()}</a>
    </nav>
    <div class="title">
      <h1>Pupitre</h1>
      <p>{q(t['tagline'])}</p>
      <div class="go"><a class="btn" href="#telecharger">{t['download_button']}</a><span>{t['systems']}</span></div>
    </div>
    <div class="hero" style="--p:22% 0">{shot(*t['hero_view'])}</div>
  </div>
</header>
<nav class="menu" id="menu" aria-label="{q(t['menu_label'])}"><div class="wrap">
  <a class="brand" href="#" title="{q(t['menu_home'])}"><img src="{t['root']}icon.svg" alt="" width="28" height="28"><span>Pupitre</span></a>
  <div class="items">
  {menu}
  </div>
</div></nav>
<main>
  <section id="partitions"><div class="wrap">
    <h2>{q(t['scores_title'])}</h2><p class="lead">{q(t['scores_text'])}</p>
    {series("scores_views","full")}
    {three("scores_points")}
  </div></section>
  <section id="instruments"><div class="wrap">
    <h2>{q(t['instruments_title'])}</h2><p class="lead">{q(t['instruments_text'])}</p>
    {series("instruments_views","score")}
  </div></section>
  <section id="jouer"><div class="wrap">
    <h2>{q(t['rhythm_title'])}</h2><p class="lead">{q(t['rhythm_text'])}</p>
    {series("rhythm_views","screen")}
    {three("rhythm_points")}
  </div></section>
  <section id="son"><div class="wrap">
    <h2>{q(t['sound_title'])}</h2><p class="lead">{q(t['sound_text'])}</p>
    {series("sound_views","whole")}
    {three("sound_points")}
  </div></section>
  <section id="affichage"><div class="wrap">
    <h2>{q(t['modes_title'])}</h2><p class="lead">{q(t['modes_text'])}</p>
    {series("modes_views","score")}
  </div></section>
  <section id="progres"><div class="wrap">
    <h2>{q(t['progress_title'])}</h2><p class="lead">{q(t['progress_text'])}</p>
    {series("progress_views","full")}
    {three("instruments_points")}
  </div></section>
  <section id="composer"><div class="wrap">
    <h2>{q(t['compose_title'])}</h2><p class="lead">{q(t['compose_text'])}</p>
    {series("compose_views","full")}
  </div></section>
  <section id="musique"><div class="wrap">
    <h2>{q(t['library_title'])}</h2><p class="lead">{q(t['library_text'])}</p>
    {series("library_views","full")}
    <div class="more"><h3>{q(t['metadata_title'])}</h3><p>{q(t['metadata_text'])}</p></div>
  </div></section>
  <section class="own" id="fichiers"><div class="wrap">
    <h2>{q(t['files_title'])}</h2><p class="lead">{q(t['files_text'])}</p>
    {three("files_points")}
  </div></section>
  <section id="telecharger"><div class="wrap">
    <h2>{q(t['download_title'])}</h2><p class="lead">{q(t['download_text'])} <span id="ver"></span></p>
    <div class="os">
      {os("windows","windows_arch","windows_button","windows-x64.msi","windows_files")}
      {os("macos","macos_arch","macos_button","macos-universal.dmg","macos_files")}
      {os("linux","linux_arch","linux_button","linux-x64.AppImage","linux_files")}
    </div>
    <div class="first">
      <details><summary>{q(t['first_windows_title'])}</summary><p>{t['first_windows_text']}</p></details>
      <details><summary>{q(t['first_macos_title'])}</summary><p>{t['first_macos_text']}</p></details>
    </div>
  </div></section>
</main>
<footer><div class="wrap">
  <span>{t['footer']}</span>
  <a href="{P}">{t['support']}</a>
  <a href="{R}/releases">{t['all_versions']}</a>
  <a href="{R}">GitHub</a>
</div></footer>
<dialog id="zoom" aria-label="Pupitre">
  <div class="pan"><img alt=""></div>
  <button class="btn" type="button">{t['zoom_close']}</button>
</dialog>
<script src="{t['root']}{asset("site.js")}"></script>
</body>
</html>
'''


for lang, target in (("fr", DOCS / "index.html"), ("en", DOCS / "en" / "index.html")):
    texts = json.loads((HERE / "texts" / f"{lang}.json").read_text(encoding="utf-8"))
    target.write_text(page(texts), encoding="utf-8")
    print("written:", target.relative_to(DOCS.parent))
for name in sorted(MISSING):
    print("missing screenshot:", name)

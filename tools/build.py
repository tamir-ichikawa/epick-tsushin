"""Rebuild the static pages with Python 3. No third-party packages required."""
from html import escape
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
ASSETS = {
    name: f"assets/{name}?v={sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:10]}"
    for name in ("mark.svg", "site.css", "menu.js")
}
PARK = json.loads((ROOT / "content/nobuto.json").read_text(encoding="utf-8"))
ARTICLE = "parks/nobuto-1chome/index.html"
CATEGORIES = {
    "parks": ("公園", "Parks"),
    "music": ("音楽", "Music"),
    "events": ("イベント", "Events"),
    "outings": ("おでかけ", "Outings"),
    "lifestyle": ("ライフスタイル", "Lifestyle"),
}
ICONS = {
    "parks": '<path fill="#80cb8a" d="M12 34a8 8 0 0 1-1-15 10 10 0 0 1 20-2 9 9 0 0 1-1 17Z"/><path d="M22 25v18m0-11-4-4m4 1 4-5M14 43h16"/>',
    "music": '<circle fill="#ad9ce2" cx="23" cy="25" r="16"/><circle fill="#fff4b6" cx="23" cy="25" r="6"/><path d="M12 25a11 11 0 0 1 9-11m6 21a11 11 0 0 0 6-7"/><circle cx="23" cy="25" r="1" fill="currentColor"/>',
    "events": '<g transform="rotate(-23 24 24)"><path fill="#ffad67" d="M5 15h36v7a3.5 3.5 0 0 0 0 7v6H5v-6a3.5 3.5 0 0 0 0-7Z"/><path stroke-dasharray="2 3" d="M31 16v18"/><path fill="#fff5bd" d="m19 19 1.5 3.6 4 .5-3 2.7.8 4-3.3-2.2-3.5 2.1.9-3.9-3-2.7 4-.5Z"/></g>',
    "outings": '<g transform="rotate(-6 24 24)"><path fill="#77c3e5" d="M5 18h9l3-5h12l3 5h9v20H5z"/><circle fill="#fff9dc" cx="24" cy="28" r="7"/><path d="M10 22h4m12 2a4 4 0 0 1 2 4"/></g>',
    "lifestyle": '<path fill="#f19dac" d="M9 22h24v7a12 12 0 0 1-24 0z"/><path d="M33 23h3c8 0 6 10-4 10M8 42h28M18 17c-5-5 4-5 0-10m7 10c-4-4 4-5 1-8"/>',
}


def icon(slug):
    return (f'<svg class="category-icon" viewBox="0 0 48 48" fill="none" '
            f'stroke="currentColor" stroke-width="2.3" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICONS[slug]}</svg>')


ARROW = '<span class="arrow" aria-hidden="true">→</span>'
PIN = '<svg class="pin" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M16 8c0 4-6 9-6 9S4 12 4 8a6 6 0 1 1 12 0Z"/><circle cx="10" cy="8" r="2"/></svg>'
BRAND = '<span class="brand-en" lang="en">EPICK</span><span class="brand-jp">通信</span>'
UI_ICONS = {
    "news": '<path fill="#ffabc0" d="M5 5h13v13a2 2 0 0 0 2 2H7a2 2 0 0 1-2-2z"/><path d="M18 9h3v9a2 2 0 0 1-2 2M8 9h6m-6 4h6m-6 3h3"/>',
    "tree": '<path fill="#a8e599" d="M8 16a4 4 0 0 1-2-7 5 5 0 0 1 10-1 4 4 0 0 1 1 8z"/><path d="M12 13v8m0-5 3-3m-5 8h5"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5" fill="#74e6dc"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5" fill="#ffde68"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
}


def ui_icon(key):
    return (f'<svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{UI_ICONS[key]}</svg>')


def art(pic, prefix, sizes):
    small, large = [prefix + escape(pic[k]) for k in ("small", "large")]
    return (f'<img class="park-art" src="{small}" srcset="{small} 720w, {large} 1440w" '
            f'sizes="{sizes}" width="{pic.get("width", 1440)}" height="{pic.get("height", 960)}" alt="{escape(pic["alt"])}">')


def tag():
    return f'<div class="meta"><span class="tag">公園</span><span class="location">{PIN}{escape(PARK["district"])}</span></div>'


def title_lines():
    return "<wbr>".join(f'<span>{escape(line)}</span>' for line in PARK["titleLines"])


def wrapped_text(text):
    lead, *phrases = text.split("\n")
    return escape(lead) + "".join(
        f'<wbr><span class="keep-phrase">{escape(phrase)}</span>' for phrase in phrases
    )


def shell(title, desc, prefix, active, body):
    menu_links = []
    for key, label in [("", "トップ")] + [(k, v[0]) for k, v in CATEGORIES.items()]:
        current = ' aria-current="page"' if key == active else ''
        if key == "parks" and active == "article":
            current = ' aria-current="location"'
        dest = f"{key}/index.html" if key else "index.html"
        glyph = icon(key) if key else ui_icon("news")
        menu_links.append(f'<a href="{prefix}{dest}"{current}>{glyph}<span>{label}</span>{ARROW}</a>')
    brand_link = f'<a class="brand" href="{prefix}index.html" aria-label="EPICK通信 トップ">{BRAND}</a>'
    home = "" if active == "" else prefix + "index.html"
    parks_current = ' aria-current="page"' if active == "parks" else ''
    if active == "article":
        parks_current = ' aria-current="location"'
    utilities = f"""<a href="{home}#latest">{ui_icon('news')}新着記事</a>
    <a href="{prefix}parks/index.html"{parks_current}>{ui_icon('tree')}公園</a>
    <a href="{home}#categories">{ui_icon('grid')}カテゴリー</a>"""
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">
<link rel="icon" href="{prefix}{ASSETS['mark.svg']}" type="image/svg+xml"><link rel="stylesheet" href="{prefix}{ASSETS['site.css']}"><script defer src="{prefix}{ASSETS['menu.js']}"></script></head>
<body><a class="skip" href="#main">本文へ移動</a>
<header class="masthead"><div class="wrap header-inner">{brand_link}
<div class="header-actions"><nav class="quick-links" aria-label="主なページ">{utilities}</nav>
<details class="menu"><summary>{ui_icon('menu')}<span>メニュー</span></summary>
<nav class="menu-panel" aria-label="サイトメニュー">{''.join(menu_links)}</nav></details></div></div></header>
<main id="main" tabindex="-1">{body}</main>
<footer><div class="wrap foot">{brand_link}<small>© EPICK通信</small></div></footer>
</body></html>
"""


def breadcrumb(prefix, slug, current=None):
    name = CATEGORIES[slug][0]
    category = f'<a href="{prefix}{slug}/index.html">{name}</a>' if current else name
    end = f'<li>{escape(current)}</li>' if current else ''
    return f'<nav class="crumb wrap" aria-label="パンくずリスト"><ol><li><a href="{prefix}index.html">トップ</a></li><li>{category}</li>{end}</ol></nav>'


def category_tiles():
    return "".join(
        f'<a class="tile theme-{slug}" href="{slug}/index.html"><span class="icon-disc">{icon(slug)}</span>'
        f'<span class="tile-name">{name}</span>{ARROW}</a>'
        for slug, (name, _) in CATEGORIES.items()
    )


def home():
    body = f"""
<section class="feature" aria-label="EPICK通信">
  <div class="festival" aria-hidden="true">
    <i class="plane a"></i><i class="plane b"></i><i class="plane c"></i><i class="plane d"></i>
    <i class="sticker tree">{icon('parks')}</i><i class="sticker record">{icon('music')}</i>
    <i class="confetti diamond"></i><i class="confetti coin"></i><i class="confetti bars"></i><i class="confetti ring"></i>
  </div>
  <div class="hero-inner"><div class="hero-title"><h1 class="wordmark" aria-label="EPICK通信">{BRAND}</h1>
  <p class="hero-intro"><span>公園から音楽まで。</span><strong>千葉のまち案内</strong></p></div>
  <div class="hero-actions"><a class="button pink" href="{ARTICLE}">{ui_icon('news')}{escape(PARK['name'])}を読む</a>
    <a class="button aqua" href="#categories">{ui_icon('grid')}カテゴリーから探す</a></div></div>
</section>
<section class="news-section band" id="latest"><div class="section-wrap">
  <div class="section-heading"><h2><span lang="en">LATEST STORIES</span>新着記事</h2></div>
  {story_card('', 'h3')}</div></section>
<section class="categories band" id="categories"><div class="section-wrap">
  <div class="section-heading"><h2><span lang="en">CATEGORY</span>カテゴリーから探す</h2></div>
  <div class="tiles">{category_tiles()}</div></div></section>"""
    return shell("EPICK通信｜千葉の地域情報", "千葉の公園、音楽、イベント、おでかけ、ライフスタイルを紹介する地域情報サイト。", "", "", body)


def story_card(prefix, heading):
    return f"""<a class="listing" href="{prefix}{ARTICLE}">
    <div class="listing-art">{art(PARK['image'], prefix, '(max-width: 680px) 92vw, 410px')}</div>
    <div class="listing-content">{tag()}<{heading} class="headline">{title_lines()}</{heading}>
      <p>{wrapped_text(PARK['summary'])}</p><span class="read-more">記事を読む {ARROW}</span></div></a>"""


def category_page(slug):
    name, en = CATEGORIES[slug]
    if slug == "parks":
        content = story_card("../", "h2")
    else:
        content = f'<div class="empty"><p>{name}の記事は準備中です。</p><a class="text-link" href="../index.html">トップに戻る {ARROW}</a></div>'
    body = f"""{breadcrumb('../', slug)}<div class="category-page theme-{slug}">
    <header class="category-heading"><div class="section-wrap"><div class="icon-disc">{icon(slug)}</div>
    <h1><span class="en-kicker" lang="en">{en.upper()}</span>{name}</h1></div></header>
    <div class="section-wrap category-results">{content}</div></div>"""
    return shell(f"{name}｜EPICK通信", f"EPICK通信の{name}の記事一覧。", "../", slug, body)


def article_page():
    park = PARK
    sections = []
    for section in park["sections"]:
        paragraphs = "".join(f'<p>{wrapped_text(p)}</p>' for p in section["paragraphs"])
        photos = "".join(
            f'<figure><img src="../../{escape(photo["src"])}" width="864" height="486" loading="lazy" '
            f'alt="{escape(photo["alt"])}"><figcaption>{escape(photo["caption"])}</figcaption></figure>'
            for photo in section.get("photos", [])
        )
        gallery = f'<div class="section-photos">{photos}</div>' if photos else ""
        sections.append(f'<section><h2>{escape(section["heading"])}</h2>{paragraphs}{gallery}</section>')
    facts = [("公園名", park["name"] + "（" + park["reading"] + "）"), ("所在地", park["address"]),
             ("アクセス", park["access"]), ("広さ", park["area"]), ("主な遊具", park["equipment"])]
    rows = "".join(f'<div><dt>{key}</dt><dd>{escape(value)}</dd></div>' for key, value in facts)
    map_url = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": park["name"] + " " + park["address"]})
    sources = "".join(f'<li><a href="{escape(url)}">{escape(label)}</a></li>' for label, url in park["sources"])
    video = park["video"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video["id"]):
        raise ValueError("YouTubeの動画IDは11文字で指定してください。")
    video_name = escape(video["credit"] + "「" + video["title"] + "」")
    video_url = "https://www.youtube.com/watch?v=" + video["id"]
    cover = park.get("articleImage", park["image"])
    body = f"""{breadcrumb('../../', 'parks', park['name'])}<article class="article">
    <header class="article-head">{tag()}<h1 class="headline">{title_lines()}</h1><p>{wrapped_text(park['summary'])}</p></header>
    <figure class="article-cover">{art(cover, '../../', '(max-width: 900px) 94vw, 900px')}<figcaption>{escape(cover.get('caption', ''))}</figcaption></figure>
    <nav class="article-nav" aria-label="記事内メニュー"><a href="#info">公園の基本情報 ↓</a><a href="#movie">動画を見る ↓</a></nav>
    <div class="reading">{''.join(sections)}
    <section id="info"><h2>公園の基本情報</h2><dl class="facts">{rows}</dl><a class="text-link" href="{escape(map_url)}">地図で場所を見る {ARROW}</a></section>
    <section id="movie"><h2>動画で見る</h2><p>{escape(video['note'])}</p><iframe class="video" title="{video_name}" src="https://www.youtube-nocookie.com/embed/{video['id']}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
    <a class="text-link" href="{video_url}">{video_name}をYouTubeで見る {ARROW}</a></section>
    <aside class="sources"><h2>参考にした公開情報</h2><ul>{sources}</ul></aside>
    <a class="back" href="../index.html">← 公園の記事一覧へ</a></div></article>"""
    return shell("".join(park["titleLines"]) + "｜EPICK通信", park["summary"].replace("\n", ""), "../../", "article", body)


def main():
    pages = {"index.html": home(), ARTICLE: article_page()}
    for slug in CATEGORIES:
        pages[f"{slug}/index.html"] = category_page(slug)
    for path, html in pages.items():
        output = ROOT / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(html, encoding="utf-8")
    print(f"{len(pages)} pages built.")


if __name__ == "__main__":
    main()

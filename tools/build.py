"""Rebuild the static pages with Python 3. No third-party packages required."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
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
BRAND = '<span class="brand-en" lang="en">EPICK</span><span class="brand-jp">通信</span><i class="brand-rays" aria-hidden="true"></i>'


def art(prefix, sizes):
    pic = PARK["image"]
    small, large = [prefix + escape(pic[k]) for k in ("small", "large")]
    return (f'<img class="park-art" src="{small}" srcset="{small} 720w, {large} 1440w" '
            f'sizes="{sizes}" width="1440" height="960" alt="{escape(pic["alt"])}">')


def tag():
    return f'<div class="meta"><span class="tag">公園</span><span class="location">{PIN}{escape(PARK["district"])}</span></div>'


def title_lines():
    return "<wbr>".join(f'<span>{escape(line)}</span>' for line in PARK["titleLines"])


def shell(title, desc, prefix, active, body):
    links = []
    for key, label in [("", "トップ")] + [(k, v[0]) for k, v in CATEGORIES.items()]:
        current = ' aria-current="page"' if key == active else ''
        if key == "parks" and active == "article":
            current = ' aria-current="location"'
        dest = f"{key}/index.html" if key else "index.html"
        links.append(f'<a class="nav-link" href="{prefix}{dest}"{current}>{label}</a>')
    brand_link = f'<a class="brand" href="{prefix}index.html" aria-label="EPICK通信 トップ">{BRAND}</a>'
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">
<link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/site.css"></head>
<body><a class="skip" href="#main">本文へ移動</a>
<header class="masthead"><div class="wrap header-inner">{brand_link}<nav class="nav" aria-label="メインメニュー">{''.join(links)}</nav></div></header>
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
<h1 class="sr-only">EPICK通信　千葉の地域情報</h1>
<section class="feature"><div class="wrap hero-grid">
  <a class="postcard" href="{ARTICLE}" aria-label="{escape(PARK['name'])}の記事を読む">
    {art('', '(max-width: 780px) 92vw, 56vw')}
    <span class="art-credit">{escape(PARK['image']['caption'])}</span>
  </a>
  <div class="feature-copy"><div class="eyebrow"><i class="spark" aria-hidden="true">✳</i><span lang="en">PICK UP</span></div>
    {tag()}<h2 class="headline">{title_lines()}</h2>
    <p>{escape(PARK['summary'])}</p><a class="button" href="{ARTICLE}">記事を読む {ARROW}</a>
  </div>
</div></section>
<section class="categories wrap"><div class="section-heading"><h2 lang="en">Category</h2><span>カテゴリーから探す</span></div><div class="tiles">{category_tiles()}</div></section>"""
    return shell("EPICK通信｜千葉の地域情報", "千葉の公園、音楽、イベント、おでかけ、ライフスタイルを紹介する地域情報サイト。", "", "", body)


def category_page(slug):
    name, en = CATEGORIES[slug]
    if slug == "parks":
        content = f"""<a class="listing" href="../{ARTICLE}">
        <div class="listing-art">{art('../', '(max-width: 640px) 90vw, 360px')}<span class="art-credit">{escape(PARK['image']['caption'])}</span></div>
        <div>{tag()}<h2>{title_lines()}</h2><p>{escape(PARK['summary'])}</p><span class="text-link">記事を読む {ARROW}</span></div></a>"""
    else:
        content = f'<div class="empty"><p>{name}の記事は準備中です。</p><a class="text-link" href="../index.html">トップに戻る {ARROW}</a></div>'
    body = f"""{breadcrumb('../', slug)}<div class="wrap category-page theme-{slug}">
    <header class="category-heading"><span class="icon-disc">{icon(slug)}</span><div><span class="en-kicker" lang="en">{en}</span><h1>{name}</h1></div></header>{content}</div>"""
    return shell(f"{name}｜EPICK通信", f"EPICK通信の{name}の記事一覧。", "../", slug, body)


def article_page():
    park = PARK
    sections = []
    for section in park["sections"]:
        paragraphs = "".join(f'<p>{escape(p)}</p>' for p in section["paragraphs"])
        sections.append(f'<section><h2>{escape(section["heading"])}</h2>{paragraphs}</section>')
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
    body = f"""{breadcrumb('../../', 'parks', park['name'])}<article class="article">
    <header class="article-head">{tag()}<h1 class="headline">{title_lines()}</h1><p>{escape(park['summary'])}</p></header>
    <figure class="article-cover">{art('../../', '(max-width: 900px) 94vw, 900px')}<figcaption>{escape(park['image']['caption'])}</figcaption></figure>
    <div class="reading">{''.join(sections)}
    <section><h2>公園の基本情報</h2><dl class="facts">{rows}</dl><a class="text-link" href="{escape(map_url)}">地図で場所を見る {ARROW}</a></section>
    <section><h2>動画で見る</h2><p>{escape(video['note'])}</p><iframe class="video" title="{video_name}" src="https://www.youtube-nocookie.com/embed/{video['id']}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
    <a class="text-link" href="{video_url}">{video_name}をYouTubeで見る {ARROW}</a></section>
    <aside class="sources"><h2>参考にした公開情報</h2><ul>{sources}</ul></aside>
    <a class="back" href="../index.html">← 公園の記事一覧へ</a></div></article>"""
    return shell("".join(park["titleLines"]) + "｜EPICK通信", park["summary"], "../../", "article", body)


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

#!/usr/bin/env python3
"""Publish Keelhouse articles whose Chicago date has arrived.

This folder starts with an underscore so GitHub Pages' Jekyll build does not
copy it to lutherdcline.com. Article HTML, the writing index, the sitemap, and
the RSS feed are written into the public tree only when an article is due.

Article 1 is marked publish_on_merge so it can go live with the change that
adds this scheduler, on or before December 15, 2026. Articles 2–6 stay out of
the public tree until their dates.

The scheduled workflow commits those files and then requests a Pages rebuild.
A push made with the Actions token does not itself start a legacy Pages build.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CHICAGO = ZoneInfo("America/Chicago")
REPO = Path(__file__).resolve().parent.parent
SITE = "https://lutherdcline.com"
KEELHOUSE_URL = "https://lutherdcline.com/keelhouse"
STRIPE_URL = "https://buy.stripe.com/9B6bIUfsPeEP06MdyA63K00"
DETAILS_LINE = f"Details and sign-up: {KEELHOUSE_URL}"
CTA_HEADING = "Start with the $100 Live Group Quickstart"
GA_ID = "G-L0D5EY8HG0"
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)
STATIC_URLS = (f"{SITE}/", f"{SITE}/keelhouse/")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
OL_RE = re.compile(r"\d+\. (.+)")


def chicago_today() -> date:
    return datetime.now(CHICAGO).date()


def load_manifest(root: Path) -> list[dict]:
    path = root / "_scheduled" / "manifest.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    articles = data["articles"]
    slugs = [article["slug"] for article in articles]
    if slugs != sorted(slugs, key=slugs.index):
        raise SystemExit("Manifest articles must stay in series order.")
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Duplicate article slug.")
    for article in articles:
        if not SLUG_RE.match(article["slug"]):
            raise SystemExit(f"Unsafe slug: {article['slug']}")
        date.fromisoformat(article["date"])
        if article["title"].startswith("Article "):
            raise SystemExit(f"Title still has an Article N prefix: {article['title']}")
        body_path = root / "_scheduled" / article["body"]
        if not body_path.is_file():
            raise SystemExit(f"Missing body: {article['body']}")
    return articles


def is_public(article: dict, today: date) -> bool:
    if article.get("publish_on_merge"):
        return True
    return date.fromisoformat(article["date"]) <= today


def read_body(root: Path, article: dict) -> str:
    text = (root / "_scheduled" / article["body"]).read_text(encoding="utf-8")
    lines = text.lstrip("\ufeff").strip().splitlines()
    expected = f"# {article['title']}"
    if not lines or lines[0] != expected:
        raise SystemExit(f"{article['slug']} title does not match its body file.")
    return "\n".join(lines[1:]).strip() + "\n"


def first_paragraph(body: str) -> str:
    for block in body.strip().split("\n\n"):
        if block.startswith("#"):
            continue
        text = re.sub(r"\s+", " ", block).strip().replace("**", "")
        if text:
            return text
    raise SystemExit("Article has no opening paragraph.")


def inline(text: str) -> str:
    escaped = html.escape(text, quote=False)
    return BOLD_RE.sub(r"<strong>\1</strong>", escaped)


def render_block(block: str) -> str:
    if block == DETAILS_LINE:
        return (
            "<p>Details and sign-up: "
            f'<a href="{KEELHOUSE_URL}">lutherdcline.com/keelhouse</a></p>\n'
            "<p>"
            f'<a class="btn btn-primary" href="{STRIPE_URL}">Sign up for the $100 Quickstart</a>'
            "</p>"
        )
    lines = block.split("\n")
    if block.startswith("## "):
        if len(lines) != 1:
            raise SystemExit(f"Heading is not on its own line: {block[:80]}")
        return f"<h2>{inline(block[3:].strip())}</h2>"
    if all(line.startswith("- ") for line in lines):
        items = "\n".join(f"  <li>{inline(line[2:].strip())}</li>" for line in lines)
        return f"<ul>\n{items}\n</ul>"
    if all(OL_RE.match(line) for line in lines):
        items = "\n".join(
            f"  <li>{inline(OL_RE.match(line).group(1).strip())}</li>" for line in lines
        )
        return f"<ol>\n{items}\n</ol>"
    if any(line.startswith(("- ", "## ")) or OL_RE.match(line) for line in lines):
        raise SystemExit(f"Mixed block was not rendered: {block[:80]}")
    return f"<p>{inline(block)}</p>"


def render_body(body: str) -> str:
    parts: list[str] = []
    in_cta = False
    for block in body.strip().split("\n\n"):
        if block == f"## {CTA_HEADING}":
            if in_cta:
                raise SystemExit("Duplicate Quickstart heading.")
            in_cta = True
            parts.append('<aside class="article-cta">')
        parts.append(render_block(block))
    if not in_cta:
        raise SystemExit("Article is missing the Quickstart section.")
    parts.append("</aside>")
    return "\n".join(parts)


def display_date(iso: str) -> str:
    published = date.fromisoformat(iso)
    return f"{published.strftime('%B')} {published.day}, {published.year}"


def rfc822(iso: str) -> str:
    published = date.fromisoformat(iso)
    moment = datetime(published.year, published.month, published.day, 0, 15, tzinfo=CHICAGO)
    return (
        f"{WEEKDAYS[published.weekday()]}, {published.day:02d} "
        f"{MONTHS[published.month - 1]} {published.year} "
        f"00:15:00 {moment.strftime('%z')}"
    )


def prefix(depth: int) -> str:
    return "../" * depth


def page_shell(
    *,
    title: str,
    description: str,
    canonical: str,
    depth: int,
    main: str,
    og_type: str,
    json_ld: dict,
) -> str:
    asset = prefix(depth)
    description_attr = html.escape(description, quote=True)
    title_text = html.escape(title)
    title_attr = html.escape(title, quote=True)
    ld = json.dumps(json_ld, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <!-- Google Analytics -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA_ID}', {{ allow_google_signals: false, allow_ad_personalization_signals: false }});
  </script>
  <script>
    document.addEventListener('click', function (event) {{
      var el = event.target;
      if (!el) return;
      if (el.nodeType !== 1) el = el.parentElement;
      if (!el || typeof el.closest !== 'function') return;
      var link = el.closest('a');
      if (!link) return;
      var href = link.href || '';
      var eventName = '';
      if (href.indexOf('buy.stripe.com/9B6bIUfsPeEP06MdyA63K00') !== -1) {{
        eventName = 'quickstart_checkout_click';
      }} else if (href.indexOf('calendar.app.google/DQtsu7BLw8Nr7i2f9') !== -1) {{
        eventName = 'booking_click';
      }}
      if (!eventName || typeof gtag !== 'function') return;
      gtag('event', eventName, {{ page_path: location.pathname, link_url: href }});
    }});
  </script>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title_text}</title>
  <meta name="description" content="{description_attr}">
  <meta name="author" content="Luther D. Cline">
  <link rel="canonical" href="{canonical}">
  <meta name="theme-color" content="#0f1f3d">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{title_attr}">
  <meta property="og:description" content="{description_attr}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="Luther D. Cline">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title_attr}">
  <meta name="twitter:description" content="{description_attr}">
  <link rel="alternate" type="application/rss+xml" title="Luther D. Cline" href="{SITE}/feed.xml">
  <link rel="icon" href="{asset}favicon.svg" type="image/svg+xml">
  <link rel="icon" href="{asset}favicon.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{asset}apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{asset}styles.css">
  <script type="application/ld+json">
  {ld}
  </script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="container nav">
      <a class="brand" href="/" aria-label="Luther D. Cline, home">LC</a>
      <nav aria-label="Primary">
        <ul>
          <li><a href="/#about">About</a></li>
          <li><a href="/#expertise">Expertise</a></li>
          <li><a href="/#credentials">Credentials</a></li>
          <li><a href="/articles/" aria-current="page">Writing</a></li>
          <li><a href="/#contact">Contact</a></li>
        </ul>
      </nav>
    </div>
  </header>
{main}
  <footer class="site-footer">
    <div class="container">
      <p>&copy; 2026 Luther D. Cline &middot; Fort Worth, Texas</p>
      <p class="muted small">Views expressed here are my own.</p>
    </div>
  </footer>
</body>
</html>
"""


def article_main(article: dict, body_html: str, previous: dict | None, nxt: dict | None) -> str:
    pager = ['<p class="article-back"><a href="/articles/">All writing</a></p>']
    if previous or nxt:
        pager.append('<nav class="article-pager" aria-label="More writing">')
        if previous:
            pager.append(
                '  <a href="/articles/'
                + previous["slug"]
                + '/">Previous<span class="pager-title">'
                + html.escape(previous["title"])
                + "</span></a>"
            )
        if nxt:
            pager.append(
                '  <a class="pager-next" href="/articles/'
                + nxt["slug"]
                + '/">Next<span class="pager-title">'
                + html.escape(nxt["title"])
                + "</span></a>"
            )
        pager.append("</nav>")
    pager_html = "\n".join(pager)
    return f"""  <main id="main">
    <article class="section article">
      <div class="container article-wrap">
        <p class="eyebrow"><a href="/keelhouse/">Keelhouse</a></p>
        <h1>{html.escape(article["title"])}</h1>
        <p class="article-meta"><time datetime="{article["date"]}">{display_date(article["date"])}</time> · Luther D. Cline</p>
        <div class="article-body">
{indent(body_html, 10)}
        </div>
        {pager_html}
      </div>
    </article>
  </main>
"""


def index_main(articles: list[dict], descriptions: dict[str, str]) -> str:
    if not articles:
        items = '        <p>No articles are published yet.</p>'
    else:
        rows = []
        for article in articles:
            rows.append(
                "        <li>\n"
                f'          <time datetime="{article["date"]}">{display_date(article["date"])}</time>\n'
                f'          <h2><a href="/articles/{article["slug"]}/">{html.escape(article["title"])}</a></h2>\n'
                f'          <p>{html.escape(descriptions[article["slug"]])}</p>\n'
                "        </li>"
            )
        items = '        <ol class="article-list">\n' + "\n".join(rows) + "\n        </ol>"
    return f"""  <main id="main">
    <section class="section writing">
      <div class="container article-wrap">
        <p class="eyebrow"><a href="/keelhouse/">Keelhouse</a></p>
        <h1>Writing</h1>
        <p class="writing-intro">How I run a small team of AI assistants: one job per bot, a record of what it did, and decisions that stay with me. This is part of <a href="/keelhouse/">Keelhouse</a>.</p>
{items}
      </div>
    </section>
  </main>
"""


def indent(text: str, spaces: int) -> str:
    pad = " " * spaces
    return "\n".join(pad + line if line else line for line in text.split("\n"))


def render_sitemap(articles: list[dict]) -> str:
    latest = articles[-1]["date"] if articles else None
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in STATIC_URLS:
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        lines.append("  </url>")
    lines.append("  <url>")
    lines.append(f"    <loc>{SITE}/articles/</loc>")
    if latest:
        lines.append(f"    <lastmod>{latest}</lastmod>")
    lines.append("  </url>")
    for article in articles:
        lines.append("  <url>")
        lines.append(f"    <loc>{SITE}/articles/{article['slug']}/</loc>")
        lines.append(f"    <lastmod>{article['date']}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_feed(articles: list[dict], descriptions: dict[str, str]) -> str:
    newest = list(reversed(articles))
    updated = rfc822(newest[0]["date"]) if newest else rfc822("2026-12-15")
    items = []
    for article in newest:
        link = f"{SITE}/articles/{article['slug']}/"
        items.append(
            "\n".join(
                [
                    "    <item>",
                    f"      <title>{html.escape(article['title'])}</title>",
                    f"      <link>{link}</link>",
                    f"      <guid isPermaLink=\"true\">{link}</guid>",
                    f"      <pubDate>{rfc822(article['date'])}</pubDate>",
                    f"      <description>{html.escape(descriptions[article['slug']])}</description>",
                    "    </item>",
                ]
            )
        )
    body = "\n".join(items)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Luther D. Cline</title>
    <link>{SITE}/articles/</link>
    <description>Notes on running a small team of AI assistants, from the work behind Keelhouse.</description>
    <language>en-us</language>
    <lastBuildDate>{updated}</lastBuildDate>
{body}
  </channel>
</rss>
"""


def write_text(path: Path, text: str, written: list[Path]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    path.write_text(text, encoding="utf-8")
    written.append(path)


def public_articles(articles: list[dict], today: date) -> list[dict]:
    return [article for article in articles if is_public(article, today)]


def publish(root: Path, today: date, dry_run: bool = False) -> dict:
    articles = load_manifest(root)
    due = public_articles(articles, today)
    held = [article for article in articles if article not in due]
    descriptions = {article["slug"]: first_paragraph(read_body(root, article)) for article in due}
    plan = {
        "today": today.isoformat(),
        "public": [article["slug"] for article in due],
        "held": [(article["slug"], article["date"]) for article in held],
        "written": [],
        "removed": [],
    }
    print(f"America/Chicago date: {today.isoformat()}")
    for article in due:
        why = "publish on merge" if article.get("publish_on_merge") and date.fromisoformat(article["date"]) > today else "due"
        print(f"  public  {article['date']}  {article['slug']}  ({why})")
    for article in held:
        print(f"  held    {article['date']}  {article['slug']}")
    if dry_run:
        print("Dry run: no files written.")
        return plan

    articles_dir = root / "articles"
    articles_dir.mkdir(parents=True, exist_ok=True)
    due_slugs = {article["slug"] for article in due}
    for child in articles_dir.iterdir():
        if child.is_dir() and child.name not in due_slugs:
            shutil.rmtree(child)
            plan["removed"].append(child.name)
            print(f"  removed {child.name}")

    written: list[Path] = []
    for index, article in enumerate(due):
        body_html = render_body(read_body(root, article))
        previous = due[index - 1] if index else None
        nxt = due[index + 1] if index + 1 < len(due) else None
        canonical = f"{SITE}/articles/{article['slug']}/"
        description = descriptions[article["slug"]]
        page = page_shell(
            title=f"{article['title']} | Luther D. Cline",
            description=description,
            canonical=canonical,
            depth=2,
            main=article_main(article, body_html, previous, nxt),
            og_type="article",
            json_ld={
                "@context": "https://schema.org",
                "@type": "BlogPosting",
                "headline": article["title"],
                "datePublished": article["date"],
                "author": {
                    "@type": "Person",
                    "name": "Luther D. Cline",
                    "url": f"{SITE}/",
                },
                "mainEntityOfPage": canonical,
                "description": description,
            },
        )
        write_text(articles_dir / article["slug"] / "index.html", page, written)

    index_description = (
        "Notes from Luther D. Cline on running a small team of AI assistants "
        "for Keelhouse: one job per bot, a record of what it did, and decisions that stay with him."
    )
    index_html = page_shell(
        title="Writing | Luther D. Cline",
        description=index_description,
        canonical=f"{SITE}/articles/",
        depth=1,
        main=index_main(due, descriptions),
        og_type="website",
        json_ld={
            "@context": "https://schema.org",
            "@type": "Blog",
            "name": "Writing",
            "url": f"{SITE}/articles/",
            "author": {"@type": "Person", "name": "Luther D. Cline", "url": f"{SITE}/"},
        },
    )
    write_text(articles_dir / "index.html", index_html, written)
    write_text(root / "sitemap.xml", render_sitemap(due), written)
    write_text(root / "feed.xml", render_feed(due, descriptions), written)
    plan["written"] = [str(path.relative_to(root)) for path in written]
    if written:
        print("Wrote:")
        for path in plan["written"]:
            print(f"  {path}")
    else:
        print("Public files already match this date.")
    return plan


def main() -> int:
    dry_run = os.environ.get("PUBLISH_DRY_RUN") == "1"
    as_of = os.environ.get("PUBLISH_AS_OF", "").strip()
    root = Path(os.environ.get("PUBLISH_ROOT", REPO)).resolve()
    if as_of:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", as_of):
            print("PUBLISH_AS_OF must be YYYY-MM-DD.", file=sys.stderr)
            return 2
        today = date.fromisoformat(as_of)
        if not dry_run and root == REPO.resolve():
            print("Refusing to publish the live site as of a pretend date.", file=sys.stderr)
            return 2
    else:
        today = chicago_today()
    publish(root, today, dry_run=dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Schedule tests for the Keelhouse articles. Run from the repo root or anywhere."""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PUBLISHER = Path(__file__).resolve().parent / "publish_scheduled_articles.py"

EXPECTED = (
    ("keep-each-bot-in-its-lane", "2026-12-15", True),
    ("what-my-ai-sends-me-at-5-am", "2026-12-22", False),
    ("the-nightly-audit", "2026-12-29", False),
    ("ai-accuracy-ledger", "2027-01-05", False),
    ("one-memory-for-every-ai", "2027-01-12", False),
    ("draft-first-no-money-out", "2027-01-19", False),
)

PHRASES = {
    "keep-each-bot-in-its-lane": "The charter says it plainly.",
    "what-my-ai-sends-me-at-5-am": "A good morning briefing is a read-only job.",
    "the-nightly-audit": "The audit doesn't fix anything.",
    "ai-accuracy-ledger": "Fixes that are never re-checked are just wishes.",
    "one-memory-for-every-ai": "Any assistant that opens my brain is supposed to read that page first.",
    "draft-first-no-money-out": "The rules are the work.",
}

FORBIDDEN = (
    "LinkedIn version",
    "Facebook/Instagram",
    "Source note",
    "app.notion.com",
    "/workspace/",
    "American Airlines",
    "remove before publishing",
    "board-inputs",
    "DRAFTS for Luther",
)


def load_publisher():
    spec = importlib.util.spec_from_file_location("publish_scheduled_articles", PUBLISHER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def public_slugs(root: Path) -> list[str]:
    articles = root / "articles"
    if not articles.is_dir():
        return []
    return sorted(path.name for path in articles.iterdir() if path.is_dir())


class PublishScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_publisher()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="keelhouse-articles-"))
        shutil.copytree(REPO / "_scheduled", self.tmp / "_scheduled")
        self.addCleanup(shutil.rmtree, self.tmp)

    def manifest(self):
        return self.mod.load_manifest(self.tmp)

    def test_manifest_dates_and_order(self):
        articles = self.manifest()
        got = [
            (article["slug"], article["date"], bool(article.get("publish_on_merge")))
            for article in articles
        ]
        self.assertEqual(got, list(EXPECTED))
        for article in articles:
            self.assertFalse(article["title"].startswith("Article "))

    def test_bodies_are_publishable_prose_only(self):
        for article in self.manifest():
            text = (self.tmp / "_scheduled" / article["body"]).read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"# {article['title']}\n"))
            self.assertIn("## Start with the $100 Live Group Quickstart", text)
            self.assertTrue(text.rstrip().endswith("https://lutherdcline.com/keelhouse"))
            for banned in FORBIDDEN:
                self.assertNotIn(banned, text, article["slug"])

    def render(self, iso: str):
        return self.mod.publish(self.tmp, date.fromisoformat(iso))

    def assert_only(self, iso: str, slugs: list[str]):
        self.render(iso)
        self.assertEqual(public_slugs(self.tmp), sorted(slugs))
        blob = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (
                self.tmp / "articles" / "index.html",
                self.tmp / "sitemap.xml",
                self.tmp / "feed.xml",
            )
        )
        for slug, _date, _merge in EXPECTED:
            if slug in slugs:
                self.assertIn(f"/articles/{slug}/", blob)
            else:
                self.assertNotIn(slug, blob)
        for banned in FORBIDDEN:
            self.assertNotIn(banned, blob)

    def test_nothing_before_its_date_except_article_one(self):
        series = [slug for slug, _date, _merge in EXPECTED]
        checkpoints = {
            "2026-12-10": series[:1],
            "2026-12-14": series[:1],
            "2026-12-15": series[:1],
            "2026-12-21": series[:1],
            "2026-12-22": series[:2],
            "2026-12-28": series[:2],
            "2026-12-29": series[:3],
            "2027-01-04": series[:3],
            "2027-01-05": series[:4],
            "2027-01-11": series[:4],
            "2027-01-12": series[:5],
            "2027-01-18": series[:5],
            "2027-01-19": series[:6],
            "2027-01-20": series[:6],
        }
        for iso, slugs in checkpoints.items():
            with self.subTest(iso=iso):
                shutil.rmtree(self.tmp / "articles", ignore_errors=True)
                for name in ("sitemap.xml", "feed.xml"):
                    path = self.tmp / name
                    if path.exists():
                        path.unlink()
                self.assert_only(iso, slugs)

    def test_later_run_removes_an_article_that_is_not_due(self):
        self.render("2027-01-19")
        self.assertEqual(len(public_slugs(self.tmp)), 6)
        self.render("2026-12-21")
        self.assertEqual(public_slugs(self.tmp), ["keep-each-bot-in-its-lane"])
        feed = (self.tmp / "feed.xml").read_text(encoding="utf-8")
        self.assertNotIn("what-my-ai-sends-me-at-5-am", feed)
        self.assertNotIn("draft-first-no-money-out", feed)

    def test_second_run_on_the_same_date_writes_nothing(self):
        first = self.render("2026-12-22")
        self.assertTrue(first["written"])
        article_one = (self.tmp / "articles" / "keep-each-bot-in-its-lane" / "index.html").read_text(encoding="utf-8")
        article_two = (self.tmp / "articles" / "what-my-ai-sends-me-at-5-am" / "index.html").read_text(encoding="utf-8")
        self.assertIn("/articles/what-my-ai-sends-me-at-5-am/", article_one)
        self.assertNotIn("the-nightly-audit", article_one)
        self.assertNotIn("the-nightly-audit", article_two)
        second = self.render("2026-12-22")
        self.assertEqual(second["written"], [])
        self.assertEqual(second["removed"], [])

    def test_published_html_has_analytics_cta_and_no_internal_notes(self):
        self.render("2027-01-19")
        for slug, phrase in PHRASES.items():
            page = (self.tmp / "articles" / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn(phrase, page)
            self.assertIn(self.mod.GA_ID, page)
            self.assertNotIn("quickstart_checkout_click", page)
            self.assertIn("booking_click", page)
            self.assertIn("typeof gtag !== 'function'", page)
            self.assertIn(self.mod.BOOKING_URL, page)
            self.assertIn("Book a free call", page)
            self.assertNotIn("stripe", page.lower())
            self.assertIn(self.mod.KEELHOUSE_URL, page)
            self.assertIn('href="../../styles.css"', page)
            self.assertNotIn("Article 1:", page)
            self.assertNotIn("Article 6:", page)
            for banned in FORBIDDEN:
                self.assertNotIn(banned, page)
        article_two = (self.tmp / "articles" / "what-my-ai-sends-me-at-5-am" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<strong>Pick three sources.</strong>", article_two)
        self.assertIn("<ol>", article_two)
        self.assertIn('href="/articles/keep-each-bot-in-its-lane/">Previous', article_two)
        self.assertIn('href="/articles/the-nightly-audit/">Next', article_two)
        ledger = (self.tmp / "articles" / "ai-accuracy-ledger" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<strong>ERR-01.</strong>", ledger)
        index = (self.tmp / "articles" / "index.html").read_text(encoding="utf-8")
        self.assertIn(self.mod.GA_ID, index)
        self.assertNotIn("quickstart_checkout_click", index)
        self.assertIn("booking_click", index)
        self.assertIn('href="../styles.css"', index)
        positions = [index.index(slug) for slug, _date, _merge in EXPECTED]
        self.assertEqual(positions, sorted(positions))

    def test_dry_run_does_not_write(self):
        self.mod.publish(self.tmp, date(2027, 1, 19), dry_run=True)
        self.assertFalse((self.tmp / "articles").exists())
        self.assertFalse((self.tmp / "sitemap.xml").exists())

    def test_live_repo_hides_future_articles(self):
        today = self.mod.chicago_today()
        articles = self.mod.load_manifest(REPO)
        index = (REPO / "articles" / "index.html").read_text(encoding="utf-8") if (REPO / "articles" / "index.html").exists() else ""
        sitemap = (REPO / "sitemap.xml").read_text(encoding="utf-8") if (REPO / "sitemap.xml").exists() else ""
        feed = (REPO / "feed.xml").read_text(encoding="utf-8") if (REPO / "feed.xml").exists() else ""
        blob = "\n".join((index, sitemap, feed))
        for article in articles:
            published_early = bool(article.get("publish_on_merge"))
            due = published_early or date.fromisoformat(article["date"]) <= today
            page = REPO / "articles" / article["slug"] / "index.html"
            if date.fromisoformat(article["date"]) > today and not published_early:
                self.assertFalse(page.exists(), article["slug"])
                self.assertNotIn(article["slug"], blob)
            if published_early:
                self.assertTrue(page.exists())
                self.assertIn(article["slug"], index)
        cname = (REPO / "CNAME").read_text(encoding="utf-8").strip()
        self.assertEqual(cname, "lutherdcline.com")
        home = (REPO / "index.html").read_text(encoding="utf-8")
        keelhouse = (REPO / "keelhouse" / "index.html").read_text(encoding="utf-8")
        self.assertIn("mailto:luther@lutherdcline.com", home)
        self.assertIn(self.mod.GA_ID, home)
        self.assertNotIn("quickstart_checkout_click", home)
        self.assertIn("booking_click", home)
        self.assertIn(self.mod.GA_ID, keelhouse)
        self.assertNotIn("quickstart_checkout_click", keelhouse)
        self.assertIn("booking_click", keelhouse)
        self.assertNotIn("stripe", keelhouse.lower())
        self.assertNotIn("American Airlines", home)
        self.assertNotIn("American Airlines", keelhouse)


if __name__ == "__main__":
    unittest.main()

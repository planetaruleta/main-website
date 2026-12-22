#!/usr/bin/env python3
"""Tests for scripts/check_site.py, on small throwaway sites. Run:
  python3 scripts/test_check_site.py
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_site as cs  # noqa: E402

ORIGIN = cs.ORIGIN


def page_html(path, *, canonical=None, robots=False, modified=None, published=None, faq=None,
              reviewed=None, body="", links=(), extra_head=""):
    graph = [{"@type": "Organization", "name": "Planeta Ruleta"},
             {"@type": "WebPage", "url": ORIGIN + path}]
    if modified:
        graph[1]["dateModified"] = modified
    if published:
        graph[1]["datePublished"] = published
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    visible_faq = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in (faq or []))
    rev = ""
    if reviewed:
        iso, text = reviewed
        rev = f'<p class="fecha" data-reviewed><time datetime="{iso}">{text}</time></p>'
    robots_tag = '<meta name="robots" content="noindex" />' if robots else ""
    anchors = "".join(f'<a href="{h}">x</a>' for h in links)
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8" />'
            f'<link rel="canonical" href="{canonical or ORIGIN + path}" />{robots_tag}{extra_head}'
            f'<script type="application/ld+json">{ld}</script></head><body>'
            f'<header><nav><a href="/">Inicio</a></nav></header><main><h1 id="top">T</h1>{rev}{body}{visible_faq}{anchors}</main></body></html>')


class Site:
    """Two pages, / and /guia/, a sitemap and pages.json. Tests tweak files then run."""

    def __init__(self, tmp: Path):
        self.root = tmp
        (tmp / "content").mkdir()
        (tmp / "guia").mkdir()
        self.write("index.html", page_html("/", modified="2026-10-24", links=["/guia/"]))
        self.write("guia/index.html", page_html("/guia/", modified="2026-11-04", published="2026-10-01",
                                                 body='<h2 id="seccion">S</h2>', links=["/"]))
        self.sitemap({"/": "2026-10-24", "/guia/": "2026-11-04"})
        self.pages_json({
            "/": {"file": "index.html", "legacy_date_modified": "2026-10-24", "legacy_lastmod": "2026-10-24",
                  "reread": None, "jsonld_types": ["Organization", "WebPage"]},
            "/guia/": {"file": "guia/index.html", "legacy_date_modified": "2026-11-04", "legacy_lastmod": "2026-11-04",
                       "reread": None, "jsonld_types": ["Organization", "WebPage"]},
        })

    def write(self, rel, text):
        (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.root / rel).write_text(text, encoding="utf-8")

    def sitemap(self, mods):
        body = "".join(f"<url><loc>{ORIGIN}{p}</loc><lastmod>{m}</lastmod></url>" for p, m in mods.items())
        self.write("sitemap.xml", f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>')

    def pages_json(self, pages, extra=None):
        f = self.root / "content/pages.json"
        if extra is None and f.exists():  # keep top-level keys such as llms_txt
            extra = {k: v for k, v in json.loads(f.read_text()).items() if k not in ("schema", "origin", "pages")}
        self.write("content/pages.json", json.dumps({"schema": 1, "origin": ORIGIN, "pages": pages, **(extra or {})}, indent=1))

    def llms(self, *lines):
        self.write("llms.txt", "# Planeta Ruleta\n" + "\n".join(lines) + "\n")

    def load(self):
        return json.loads((self.root / "content/pages.json").read_text())

    def run(self, **kw):
        args = Namespace(today=kw.get("today", "2026-12-02"), logs_root=kw.get("logs_root"), enforce_inlinks=False,
                         no_guillemets=kw.get("no_guillemets", False), no_generators=True, base=kw.get("base"),
                         layout_only=kw.get("layout_only", False), require_base=kw.get("require_base", False))
        return cs.run(self.root, args)


def checks(report, kind="fails"):
    return [c for c, _ in getattr(report, kind)]


class CheckSite(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.s = Site(Path(self._t.name))

    def make_log(self, text="Date: 2 Dec 2026 (IL)\nUNCHANGED: x\n", name="log.md"):
        f = self.s.root / name
        f.write_text(text, encoding="utf-8")
        return name, hashlib.sha256(f.read_bytes()).hexdigest()

    def set_reread(self, path="/guia/", date="2026-12-02", sha=None, log="log.md", html=True, sitemap=True, jsonld=True):
        pj = self.s.load()
        pj["pages"][path]["reread"] = {"date": date, "log": log, "log_sha256": sha}
        self.s.pages_json(pj["pages"])
        d = cs.parse_date(date)
        file = pj["pages"][path]["file"]
        self.s.write(file, page_html(path, modified=date if jsonld else "2026-11-04", published="2026-10-01",
                                      reviewed=(date, cs.visible_line(d)) if html else None, body='<h2 id="seccion">S</h2>',
                                      links=["/"]))
        if sitemap:
            self.s.sitemap({"/": "2026-10-24", "/guia/": date})

    # ---- baseline
    def test_clean_site_passes(self):
        """Baseline: a site that follows pages.json passes (R-BD(2) check sentence, nothing moved)."""
        r = self.s.run()
        self.assertEqual(r.fails, [])

    # ---- structure
    def test_sitemap_missing_page(self):
        self.s.sitemap({"/": "2026-10-24"})
        self.assertIn("sitemap", checks(self.s.run()))

    def test_canonical_wrong(self):
        self.s.write("guia/index.html", page_html("/guia/", canonical=ORIGIN + "/otra/", modified="2026-11-04", links=["/"]))
        self.assertIn("canonical", checks(self.s.run()))

    def test_robots_meta_fails(self):
        self.s.write("guia/index.html", page_html("/guia/", robots=True, modified="2026-11-04", links=["/"]))
        self.assertIn("robots", checks(self.s.run()))

    def test_jsonld_type_lost(self):
        pj = self.s.load()
        pj["pages"]["/guia/"]["jsonld_types"].append("FAQPage")
        self.s.pages_json(pj["pages"])
        self.assertIn("jsonld", checks(self.s.run()))

    def test_jsonld_invalid(self):
        raw = page_html("/guia/", modified="2026-11-04", links=["/"]).replace('"@graph"', '"@graph" BROKEN')
        self.s.write("guia/index.html", raw)
        self.assertIn("jsonld", checks(self.s.run()))

    # ---- legacy dates (no re-read)
    def test_lastmod_moved_without_reread(self):
        self.s.sitemap({"/": "2026-10-24", "/guia/": "2026-12-02"})
        self.assertIn("dates", checks(self.s.run()))

    def test_date_modified_moved_without_reread(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-12-02", links=["/"]))
        self.s.sitemap({"/": "2026-10-24", "/guia/": "2026-12-02"})
        self.assertIn("dates", checks(self.s.run()))

    def test_lastmod_differs_from_date_modified(self):
        self.s.sitemap({"/": "2026-10-24", "/guia/": "2026-11-10"})
        pj = self.s.load()
        pj["pages"]["/guia/"]["legacy_lastmod"] = "2026-11-10"
        self.s.pages_json(pj["pages"])
        self.assertIn("dates", checks(self.s.run()))

    def test_visible_line_without_reread_fails(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"],
                                                   reviewed=("2026-11-04", "Revisado el 4 nov 2026")))
        r = self.s.run()
        self.assertTrue(any("no reread" in m for c, m in r.fails if c == "dates"))

    def hand_byline(self, text="Revisado el 25 nov 2026. Editor"):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"], body=f"<p>{text}</p>"))

    def test_hand_byline_equal_to_legacy_header_passes(self):
        """Allowed by Peter Q1 and R-BF(2): a hand-written header equal to its frozen legacy_visible_header."""
        self.hand_byline()
        pj = self.s.load()
        pj["pages"]["/guia/"]["legacy_visible_header"] = "2026-11-25"
        self.s.pages_json(pj["pages"])
        self.assertEqual(self.s.run().fails, [])

    def test_hand_byline_moved_without_reread_fails(self):
        self.hand_byline("Revisado el 2 dic 2026. Editor")
        pj = self.s.load()
        pj["pages"]["/guia/"]["legacy_visible_header"] = "2026-11-25"
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("legacy_visible_header" in m for c, m in self.s.run().fails if c == "dates"))

    def test_hand_byline_added_without_reread_fails(self):
        self.hand_byline()
        self.assertTrue(any("legacy_visible_header" in m for c, m in self.s.run().fails if c == "dates"))

    def test_hand_byline_left_beside_other_reread_date_fails(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-12-02", published="2026-10-01",
                                                   reviewed=("2026-12-02", "Revisado el 2 dic 2026"),
                                                   body="<p>Revisado el 25 nov 2026. Editor</p>", links=["/"]))
        self.assertTrue(any("left beside" in m for c, m in self.s.run().fails if c == "dates"))

    def test_hand_byline_equal_to_reread_passes(self):
        """Allowed by A1 and R-BF(2): the old header may stay when it carries the same date as the re-read."""
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-12-02", published="2026-10-01",
                                                   reviewed=("2026-12-02", "Revisado el 2 dic 2026"),
                                                   body="<p>Revisado el 2 dic 2026. Editor</p>", links=["/"]))
        self.assertEqual(self.s.run().fails, [])

    def test_byline_after_first_h2_is_not_a_header(self):
        """Scope of the header rule (R-BF(2)): only the block between the first h1 and the first h2; per-line stamps are R-AU."""
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"],
                                                   body="<h2>S</h2><p>Revisado el 25 nov 2026</p>"))
        self.assertEqual(self.s.run().fails, [])

    def test_hidden_marker_fails(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        f = self.s.root / "guia/index.html"
        f.write_text(f.read_text(encoding="utf-8").replace("data-reviewed", "data-reviewed hidden"), encoding="utf-8")
        self.assertTrue(any("hidden" in m for c, m in self.s.run().fails if c == "dates"))

    def test_duplicate_sitemap_loc_fails(self):
        f = self.s.root / "sitemap.xml"
        f.write_text(f.read_text().replace("</urlset>", f"<url><loc>{ORIGIN}/guia/</loc><lastmod>2026-11-04</lastmod></url></urlset>"))
        self.assertTrue(any("more than once" in m for c, m in self.s.run().fails if c == "sitemap"))

    def test_seeded_reread_date_warns_and_log_contract_warns(self):
        log, sha = self.make_log(text="Date: 2026-11-04\nanything\n")
        self.set_reread(date="2026-11-04", sha=sha, log=log)
        self.assertEqual(self.s.run().fails, [])
        warns = [m for c, m in self.s.run().warns if c == "dates"]
        self.assertTrue(any("legacy machine date" in m for m in warns))
        self.assertTrue(any("'Page: /guia/'" in m for m in warns))
        self.assertTrue(any("Scope: whole page" in m for m in warns))

    def test_log_with_page_and_scope_has_no_log_warning(self):
        log, sha = self.make_log(text="Date: 2026-12-02\nPage: /guia/\nScope: whole page, claim by claim\n")
        self.set_reread(sha=sha, log=log)
        self.assertEqual([m for c, m in self.s.run().warns if "log has no" in m], [])

    def test_require_base_without_pages_json_at_base_fails(self):
        self.git("init", "-q", "-b", "main")
        (self.s.root / "x.txt").write_text("x")
        self.git("add", "x.txt")
        self.git("commit", "-q", "-m", "base without pages.json")
        self.assertEqual(self.s.run(base="main").fails, [])
        r = self.s.run(base="main", require_base=True)
        self.assertTrue(any(c == "base" for c, _ in r.fails))

    def test_page_without_date_modified(self):
        """Allowed by R-AW(1): the rule applies only to pages that have a dateModified."""
        pj = self.s.load()
        pj["pages"]["/"]["legacy_date_modified"] = None
        self.s.pages_json(pj["pages"])
        self.s.write("index.html", page_html("/", links=["/guia/"]))
        self.assertEqual(self.s.run().fails, [])

    # ---- re-read
    def test_good_reread_passes(self):
        """R-BD(2): all three outputs equal reread.date with a matching log."""
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        self.assertEqual(self.s.run().fails, [])

    def test_reread_visible_line_missing(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log, html=False)
        self.assertIn("dates", checks(self.s.run()))

    def test_reread_jsonld_not_moved(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log, jsonld=False)
        self.assertIn("dates", checks(self.s.run()))

    def test_reread_sitemap_not_moved(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log, sitemap=False)
        self.assertIn("dates", checks(self.s.run()))

    def test_reread_wrong_visible_format(self):
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-12-02", published="2026-10-01",
                                                   reviewed=("2026-12-02", "Actualizado el 2 de diciembre de 2026"),
                                                   body='<h2 id="seccion">S</h2>', links=["/"]))
        self.assertTrue(any("visible line" in m for c, m in self.s.run().fails))

    def test_reread_log_hash_mismatch(self):
        log, _ = self.make_log()
        self.set_reread(sha="0" * 64, log=log)
        self.assertTrue(any("sha256" in m for c, m in self.s.run().fails))

    def test_reread_log_missing(self):
        self.set_reread(sha="0" * 64, log="nope.md")
        self.assertTrue(any("not found" in m for c, m in self.s.run().fails))

    def test_reread_log_date_differs(self):
        log, sha = self.make_log("Date: 1 Dec 2026\n")
        self.set_reread(sha=sha, log=log)
        self.assertTrue(any("log date" in m for c, m in self.s.run().fails))

    def test_reread_in_the_future(self):
        log, sha = self.make_log("Date: 2026-12-09\n")
        self.set_reread(date="2026-12-09", sha=sha, log=log)
        self.assertTrue(any("after today" in m for c, m in self.s.run().fails))

    def test_reread_before_date_published(self):
        log, sha = self.make_log("Date: 2026-09-01\n")
        self.set_reread(date="2026-09-01", sha=sha, log=log)
        self.assertTrue(any("before datePublished" in m for c, m in self.s.run().fails))

    def test_logs_root(self):
        """Peter Q2: logs are read from --logs-root."""
        sub = self.s.root / "logs"
        sub.mkdir()
        (sub / "l.md").write_text("Fecha: 2 de diciembre de 2026\n", encoding="utf-8")
        sha = hashlib.sha256((sub / "l.md").read_bytes()).hexdigest()
        self.set_reread(sha=sha, log="l.md")
        self.assertTrue(any("not found" in m for c, m in self.s.run().fails))
        self.assertEqual(self.s.run(logs_root=str(sub)).fails, [])

    # ---- faq
    def test_faq_parity(self):
        """R-AI(1) and R-BB(2): FAQ text equals the visible text on decoded text."""
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"],
                                                   faq=[("¿Pregunta?", "Respuesta con <a href='/'>enlace</a>.")]))
        self.assertEqual(self.s.run().fails, [])

    def test_faq_answer_differs_from_visible(self):
        raw = page_html("/guia/", modified="2026-11-04", links=["/"], faq=[("¿Pregunta?", "Respuesta A.")])
        self.s.write("guia/index.html", raw.replace("<p>Respuesta A.</p>", "<p>Respuesta B.</p>"))
        self.assertIn("faq", checks(self.s.run()))

    def test_faq_in_closed_fold_warns(self):
        """R-AW(2): a closed fold is a warning here, not a failure; standing lines are a gate step."""
        raw = page_html("/guia/", modified="2026-11-04", links=["/"], faq=[("¿Pregunta?", "Respuesta A.")])
        raw = raw.replace("<h3>¿Pregunta?</h3><p>Respuesta A.</p>", "<details><summary>¿Pregunta?</summary><p>Respuesta A.</p></details>")
        self.s.write("guia/index.html", raw)
        r = self.s.run()
        self.assertEqual(r.fails, [])
        self.assertIn("faq", checks(r, "warns"))

    # ---- links
    def test_broken_link(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/no-existe/"]))
        self.assertIn("links", checks(self.s.run()))

    def test_broken_anchor(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/#falta"]))
        self.assertIn("links", checks(self.s.run()))

    def test_good_anchor_and_external_ignored(self):
        """External links are out of scope; local anchors must resolve."""
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04",
                                                   links=["/#top", "#seccion", "https://t.me/planetaruleta", "mailto:a@b.c", ORIGIN + "/"],
                                                   body='<h2 id="seccion">S</h2>'))
        self.assertEqual(self.s.run().fails, [])

    # ---- guillemets
    def test_guillemets_counted_only_on_request(self):
        """R-BB: the sweep gate is --no-guillemets; the count alone never fails."""
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"], body="<p>\u00abhola\u00bb</p>"))
        self.assertEqual(self.s.run().fails, [])
        self.assertIn("guillemets", checks(self.s.run(no_guillemets=True)))

    def guillemet_fails(self):
        return [f for f in self.s.run(no_guillemets=True).fails if f[0] == "guillemets"]

    def test_guillemets_novedades_source_field_is_not_output(self):
        """R-BB(4): render_novedades.py never prints "source", so marks there do not fail the sweep gate."""
        item = {"date": "2026-11-01", "title": "T", "href": "/", "line": "L", "source": "\u00abfuente\u00bb"}
        self.s.write("content/novedades.json", json.dumps({"note": "\u00abn\u00bb", "items": [item]}))
        self.assertEqual(self.guillemet_fails(), [])

    def test_guillemets_novedades_output_fields_fail(self):
        """R-BB(4): date, title, href and line are printed, so a mark in any of them fails."""
        for key in ("title", "line", "href", "date"):
            item = {"date": "2026-11-01", "title": "T", "href": "/", "line": "L", "source": "s"}
            item[key] = "\u00abx\u00bb"
            self.s.write("content/novedades.json", json.dumps({"items": [item]}))
            self.assertTrue(self.guillemet_fails(), key)

    def test_guillemets_entity_and_escape_forms_in_html_count(self):
        """R-BB(4), R-AR(4)(e): &laquo;, &#171; and a \\u00ab inside JSON-LD render as a guillemet, so they count."""
        for form in ("&laquo;x&raquo;", "&#171;x&#187;", "&#xAB;x&#xBB;", "\\u00abx\\u00bb"):
            self.s.write("faq/index.html", f"<p>{form}</p>")
            self.assertTrue(self.guillemet_fails(), form)

    def test_guillemets_novedades_non_string_title_and_missing_items_count(self):
        """R-BB(4): render_novedades prints str(value), so a mark in a dict key of a title counts; no "items" list counts whole."""
        item = {"date": "2026-11-01", "title": {"\u00abk\u00bb": "v"}, "href": "/", "line": "L"}
        self.s.write("content/novedades.json", json.dumps({"items": [item]}))
        self.assertTrue(self.guillemet_fails())
        self.s.write("content/novedades.json", json.dumps({"entries": [{"title": "\u00abx\u00bb"}]}))
        self.assertTrue(self.guillemet_fails())

    def test_guillemets_intel_json_is_not_output(self):
        """R-BB(4): the intel pack is read only for an assert, so its marks do not fail the sweep gate."""
        self.s.write("content/intel/pack.json", json.dumps({"note": "\u00abx\u00bb"}))
        self.assertEqual(self.guillemet_fails(), [])

    def test_guillemets_senales_and_unclassified_content_json_count_whole(self):
        """R-BB(4): senales.json is rendered; an unclassified content json counts until it is listed."""
        self.s.write("content/senales.json", json.dumps({"senales": [{"id": "a", "resumen": "\u00abx\u00bb"}]}))
        self.assertTrue(self.guillemet_fails())
        self.s.write("content/senales.json", json.dumps({"senales": []}))
        self.assertEqual(self.guillemet_fails(), [])
        self.s.write("content/new.json", json.dumps({"a": "\u00abx\u00bb"}))
        self.assertTrue(self.guillemet_fails())

    def test_guillemets_escaped_in_json_are_counted(self):
        """R-BB(4): a mark written as a json escape in a field that reaches output is the same mark."""
        self.s.write("content/novedades.json", '{"items": [{"title": "\\u00abx\\u00bb", "source": "s"}]}')
        self.assertTrue(self.guillemet_fails())

    def test_guillemets_novedades_bad_json_counts_whole(self):
        """R-BB(4): json that cannot be read cannot be narrowed, so it counts whole."""
        self.s.write("content/novedades.json", "{ \u00abbroken")
        self.assertTrue(self.guillemet_fails())

    def test_guillemets_public_html_still_fails_beside_excluded_fields(self):
        """R-BB(4): excluding source fields does not relax html."""
        self.s.write("content/novedades.json", json.dumps({"items": [{"source": "\u00ab\u00bb"}]}))
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"], body="<p>\u00abhola\u00bb</p>"))
        self.assertTrue(self.guillemet_fails())

    # ---- base comparison
    def git(self, *a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.s.root, check=True, capture_output=True)

    def test_base_rules(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.assertEqual(self.s.run(base="main", layout_only=True).fails, [])
        # layout-only PR that touches pages.json
        pj = self.s.load()
        pj["pages"]["/"]["jsonld_types"].append("Article")
        self.s.pages_json(pj["pages"])
        self.assertIn("base", checks(self.s.run(base="main", layout_only=True)))
        # legacy dates never move
        pj = self.s.load()
        pj["pages"]["/"]["jsonld_types"].remove("Article")
        pj["pages"]["/"]["legacy_lastmod"] = "2026-12-01"
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("legacy" in m for c, m in self.s.run(base="main").fails if c == "base"))
        # reread changed with the same log is a finding; with a new log it is allowed
        self.git("checkout", "-q", "--", ".")
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "reread")
        self.git("tag", "with-reread")
        pj = self.s.load()
        pj["pages"]["/guia/"]["reread"]["date"] = "2026-12-01"
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("without a new log" in m for c, m in self.s.run(base="with-reread").fails if c == "base"))

    # ---- feed pages (Q3)
    def make_feed(self, modified="2026-12-01", reviewed=None, lastmod=None, sitemap=True):
        cs.FEED_PAGES = {"/guia/"}  # the throwaway site's one feed page
        self.addCleanup(setattr, cs, "FEED_PAGES", {"/actualidad/"})
        pj = self.s.load()
        pj["pages"]["/guia/"]["type"] = "feed"
        self.s.pages_json(pj["pages"])
        self.s.write("guia/index.html", page_html("/guia/", modified=modified, published="2026-10-01", reviewed=reviewed,
                                                   body='<h2 id="seccion">S</h2>', links=["/"]))
        self.s.sitemap({"/": "2026-10-24", "/guia/": lastmod or modified})

    def test_feed_date_moves_without_reread(self):
        """Allowed by Peter Q3: a feed page moves with its generator, with equal dates, and carries no re-read."""
        self.make_feed()
        self.assertEqual(self.s.run().fails, [])

    def test_feed_still_needs_equal_lastmod(self):
        self.make_feed(lastmod="2026-11-30")
        self.assertIn("dates", checks(self.s.run()))

    def test_feed_visible_line_must_equal_date_modified(self):
        self.make_feed(reviewed=("2026-12-01", "Actualizado el 1 dic 2026"))
        self.assertEqual(self.s.run().fails, [])
        self.make_feed(reviewed=("2026-11-30", "Actualizado el 30 nov 2026"))
        self.assertTrue(any("visible line" in m or "<time" in m for c, m in self.s.run().fails))

    def test_feed_carries_no_reread(self):
        log, sha = self.make_log()
        self.make_feed()
        pj = self.s.load()
        pj["pages"]["/guia/"]["reread"] = {"date": "2026-12-01", "log": log, "log_sha256": sha}
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("feed page carries no reread" in m for c, m in self.s.run().fails))

    def test_feed_date_in_future_or_before_published_fails(self):
        self.make_feed(modified="2026-12-03")
        self.assertTrue(any("after today" in m for c, m in self.s.run().fails))
        self.make_feed(modified="2026-09-30")
        self.assertTrue(any("before datePublished" in m for c, m in self.s.run().fails))

    def test_unknown_page_type_fails(self):
        pj = self.s.load()
        pj["pages"]["/guia/"]["type"] = "blog"
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("unknown type" in m for c, m in self.s.run().fails))

    def test_type_cannot_change_against_base(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        pj = self.s.load()
        pj["pages"]["/guia/"]["type"] = "feed"
        self.s.pages_json(pj["pages"])
        self.assertTrue(any("type changed" in m for c, m in self.s.run(base="main").fails if c == "base"))

    # ---- llms.txt dated lines (Q4)
    PLINKO = "- [Guia](" + ORIGIN + "/guia/): Texto. Revisado el 30 oct 2026."
    STAKE = "- [Home](" + ORIGIN + "/): Sus Terms (revisado 30 oct 2026) y el help (revisado 31 oct 2026)."

    def freeze_llms(self):
        pj = self.s.load()
        self.s.pages_json(pj["pages"], {"llms_txt": [
            {"url": "/guia/", "kind": "page", "dates": ["2026-10-30"]},
            {"url": "/", "kind": "stamps", "dates": ["2026-10-30", "2026-10-31"]}]})
        self.s.llms(self.PLINKO, self.STAKE)

    def test_llms_frozen_lines_pass(self):
        """Peter Q4: dated llms.txt lines equal their frozen dates."""
        self.freeze_llms()
        self.assertEqual(self.s.run().fails, [])

    def test_llms_line_moved_without_reread_fails(self):
        self.freeze_llms()
        self.s.llms(self.PLINKO.replace("30 oct", "2 dic"), self.STAKE)
        self.assertTrue(any("frozen" in m for c, m in self.s.run().fails if c == "llms"))
        self.s.llms(self.PLINKO, self.STAKE.replace("31 oct", "2 dic"))
        self.assertIn("llms", checks(self.s.run()))

    def test_llms_new_dated_line_must_be_frozen(self):
        self.freeze_llms()
        self.s.llms(self.PLINKO, self.STAKE, "- [Otra](" + ORIGIN + "/otra/): Revisado el 1 dic 2026.")
        self.assertTrue(any("does not freeze" in m for c, m in self.s.run().fails if c == "llms"))

    def test_llms_dated_line_removed_without_reread_fails(self):
        self.freeze_llms()
        self.s.llms(self.PLINKO.replace("Revisado el 30 oct 2026.", ""), self.STAKE)
        self.assertTrue(any("missing" in m for c, m in self.s.run().fails if c == "llms"))

    def test_llms_page_line_follows_reread(self):
        self.freeze_llms()
        log, sha = self.make_log()
        self.set_reread(sha=sha, log=log)
        pj = self.s.load()
        self.s.pages_json(pj["pages"], {"llms_txt": pj["llms_txt"]})
        self.assertTrue(any("reread.date" in m for c, m in self.s.run().fails if c == "llms"))
        self.s.llms(self.PLINKO.replace("30 oct", "2 dic"), self.STAKE)
        self.assertEqual([f for f in self.s.run().fails if f[0] == "llms"], [])

    def test_llms_stamps_change_with_reread_warns(self):
        self.freeze_llms()
        log, sha = self.make_log()
        self.set_reread(path="/", sha=sha, log=log)
        pj = self.s.load()
        self.s.pages_json(pj["pages"], {"llms_txt": pj["llms_txt"]})
        self.s.llms(self.PLINKO, self.STAKE.replace("31 oct", "1 dic"))
        r = self.s.run()
        self.assertEqual([f for f in r.fails if f[0] == "llms"], [])
        self.assertIn("llms", checks(r, "warns"))

    def test_llms_dates_cannot_change_against_base(self):
        self.freeze_llms()
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        pj = self.s.load()
        pj["llms_txt"][0]["dates"] = ["2026-12-02"]
        self.s.pages_json(pj["pages"], {"llms_txt": pj["llms_txt"]})
        self.s.llms(self.PLINKO.replace("30 oct", "2 dic"), self.STAKE)
        self.assertTrue(any("llms_txt dates changed" in m for c, m in self.s.run(base="main").fails if c == "base"))

    # ---- addendum A (gate of dd3fe362)
    def test_feed_is_limited_to_the_allowlist(self):
        pj = self.s.load()
        pj["pages"]["/guia/"]["type"] = "feed"
        self.s.pages_json(pj["pages"])
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-12-01", published="2026-10-01", links=["/"]))
        self.s.sitemap({"/": "2026-10-24", "/guia/": "2026-12-01"})
        r = self.s.run()
        self.assertTrue(any("type feed is allowed only" in m for c, m in r.fails))
        self.assertTrue(any("no reread is logged" in m for c, m in r.fails))  # and it is still judged as a page

    def test_feed_visible_line_says_actualizado_not_revisado(self):
        self.make_feed(reviewed=("2026-12-01", "Revisado el 1 dic 2026"))
        self.assertTrue(any("updated, not reviewed" in m for c, m in self.s.run().fails))

    def test_llms_any_date_wording_must_be_frozen(self):
        self.freeze_llms()
        for extra in (" Recogido el 2 dic 2026.", " 2026-12-02.", " 02/12/2026.", " Capturada el 2 de diciembre de 2026."):
            self.s.llms(self.PLINKO, self.STAKE, "- [Otra](" + ORIGIN + "/otra/): Texto." + extra)
            self.assertTrue(any("does not freeze" in m for c, m in self.s.run().fails), extra)

    def test_log_outside_logs_root_fails(self):
        outside = self.s.root.parent / (self.s.root.name + "-outside.md")
        outside.write_text("Date: 2 Dec 2026\nPage: /guia/\nScope: whole page\n", encoding="utf-8")
        self.addCleanup(outside.unlink)
        sha = hashlib.sha256(outside.read_bytes()).hexdigest()
        for ref in (str(outside), "../" + outside.name):
            self.set_reread(sha=sha, log=ref)
            self.assertTrue(any("outside --logs-root" in m for c, m in self.s.run().fails), ref)

    def test_log_for_another_page_or_partial_scope_fails(self):
        log, sha = self.make_log(text="Date: 2026-12-02\nPage: /otra/\nScope: whole page\n")
        self.set_reread(sha=sha, log=log)
        self.assertTrue(any("is for page" in m for c, m in self.s.run().fails))
        log, sha = self.make_log(text="Date: 2026-12-02\nPage: /guia/\nScope: partial check\n")
        self.set_reread(sha=sha, log=log)
        self.assertTrue(any("only a whole-page re-read" in m for c, m in self.s.run().fails))

    def test_log_root_missing_or_empty_fails_when_a_reread_is_set(self):
        log, sha = self.make_log(text="Date: 2026-12-02\nPage: /guia/\nScope: whole page\n")
        self.set_reread(sha=sha, log=log)
        empty = self.s.root / "empty"
        empty.mkdir()
        for root in (str(self.s.root / "nope"), str(empty)):
            self.assertTrue(any("not found" in m for c, m in self.s.run(logs_root=root).fails), root)

    def test_today_default_is_the_israel_day(self):
        d = cs.today_il()
        self.assertLessEqual(abs((d - cs.date.today()).days), 1)

    def test_date_helpers(self):
        self.assertEqual(cs.visible_line(cs.parse_date("2026-12-02")), "Revisado el 2 dic 2026")
        self.assertEqual(cs.parse_date("2 de diciembre de 2026").isoformat(), "2026-12-02")
        self.assertEqual(cs.parse_date("25 nov 2026").isoformat(), "2026-11-25")
        self.assertEqual(cs.parse_date("Dec 2 2026"), None)
        self.assertEqual(cs.parse_date("2 Dec 2026 (IL)").isoformat(), "2026-12-02")


if __name__ == "__main__":
    unittest.main(verbosity=1)

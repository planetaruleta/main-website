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
        (self.root / rel).write_text(text, encoding="utf-8")

    def sitemap(self, mods):
        body = "".join(f"<url><loc>{ORIGIN}{p}</loc><lastmod>{m}</lastmod></url>" for p, m in mods.items())
        self.write("sitemap.xml", f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>')

    def pages_json(self, pages):
        self.write("content/pages.json", json.dumps({"schema": 1, "origin": ORIGIN, "pages": pages}, indent=1))

    def load(self):
        return json.loads((self.root / "content/pages.json").read_text())

    def run(self, **kw):
        args = Namespace(today=kw.get("today", "2026-12-02"), logs_root=kw.get("logs_root"), enforce_inlinks=False,
                         no_guillemets=kw.get("no_guillemets", False), no_generators=True, base=kw.get("base"),
                         layout_only=kw.get("layout_only", False))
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

    def test_hand_byline_without_marker_is_ignored(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"],
                                                   body="<p>Revisado el 25 nov 2026. Editor</p>"))
        self.assertEqual(self.s.run().fails, [])

    def test_page_without_date_modified(self):
        pj = self.s.load()
        pj["pages"]["/"]["legacy_date_modified"] = None
        self.s.pages_json(pj["pages"])
        self.s.write("index.html", page_html("/", links=["/guia/"]))
        self.assertEqual(self.s.run().fails, [])

    # ---- re-read
    def test_good_reread_passes(self):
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
        sub = self.s.root / "logs"
        sub.mkdir()
        (sub / "l.md").write_text("Fecha: 2 de diciembre de 2026\n", encoding="utf-8")
        sha = hashlib.sha256((sub / "l.md").read_bytes()).hexdigest()
        self.set_reread(sha=sha, log="l.md")
        self.assertTrue(any("not found" in m for c, m in self.s.run().fails))
        self.assertEqual(self.s.run(logs_root=str(sub)).fails, [])

    # ---- faq
    def test_faq_parity(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"],
                                                   faq=[("¿Pregunta?", "Respuesta con <a href='/'>enlace</a>.")]))
        self.assertEqual(self.s.run().fails, [])

    def test_faq_answer_differs_from_visible(self):
        raw = page_html("/guia/", modified="2026-11-04", links=["/"], faq=[("¿Pregunta?", "Respuesta A.")])
        self.s.write("guia/index.html", raw.replace("<p>Respuesta A.</p>", "<p>Respuesta B.</p>"))
        self.assertIn("faq", checks(self.s.run()))

    def test_faq_in_closed_fold_warns(self):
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
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04",
                                                   links=["/#top", "#seccion", "https://t.me/planetaruleta", "mailto:a@b.c", ORIGIN + "/"],
                                                   body='<h2 id="seccion">S</h2>'))
        self.assertEqual(self.s.run().fails, [])

    # ---- guillemets
    def test_guillemets_counted_only_on_request(self):
        self.s.write("guia/index.html", page_html("/guia/", modified="2026-11-04", links=["/"], body="<p>\u00abhola\u00bb</p>"))
        self.assertEqual(self.s.run().fails, [])
        self.assertIn("guillemets", checks(self.s.run(no_guillemets=True)))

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

    def test_date_helpers(self):
        self.assertEqual(cs.visible_line(cs.parse_date("2026-12-02")), "Revisado el 2 dic 2026")
        self.assertEqual(cs.parse_date("2 de diciembre de 2026").isoformat(), "2026-12-02")
        self.assertEqual(cs.parse_date("25 nov 2026").isoformat(), "2026-11-25")
        self.assertEqual(cs.parse_date("Dec 2 2026"), None)
        self.assertEqual(cs.parse_date("2 Dec 2026 (IL)").isoformat(), "2026-12-02")


if __name__ == "__main__":
    unittest.main(verbosity=1)

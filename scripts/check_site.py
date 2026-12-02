#!/usr/bin/env python3
"""Guardrails for the static site. Standard library only. Run from anywhere.

What it checks (each check has an id, shown in the report):
  sitemap     sitemap.xml lists exactly the pages in content/pages.json, each file exists
  canonical   one canonical per page, equal to the page URL on the www host
  robots      no robots meta (no noindex) on any page
  jsonld      every JSON-LD block parses; each page keeps the @type set recorded in pages.json
  dates       the date rules of R-AW(1), R-BD(2) and R-AH(3), see "Dates" below
  faq         FAQPage questions and answers appear in the visible text of the page
  links       internal links and #anchors resolve; inlink counts are reported
  guillemets  counts of the guillemet marks in public files (fails only with --no-guillemets)
  generators  the --check mode of the render scripts that have one (--no-generators skips)

Dates (content/pages.json). Each page has:
  legacy_date_modified  the page's JSON-LD dateModified before the redesign, or null
  legacy_lastmod        its sitemap lastmod before the redesign
  reread                null, or {"date": "YYYY-MM-DD", "log": path, "log_sha256": hex}
A page with reread null: lastmod equals legacy_lastmod, every dateModified equals
legacy_date_modified (and lastmod, R-AW(1)), and it shows no visible review line.
A page with reread: the visible line, its <time datetime>, JSON-LD dateModified and lastmod
are all equal to reread.date. The log must exist, hash to log_sha256 and carry the same date.
The date is not after today and not before datePublished.
Copying a legacy date into reread is not a re-read (R-BD(2)); only a logged whole-page
re-read sets it.

The visible line is the one element marked data-reviewed, for example
  <p class="fecha" data-reviewed><time datetime="2026-12-02">Revisado el 2 dic 2026</time></p>
Hand-written bylines on existing pages carry no marker and are not touched.

Usage:
  python3 scripts/check_site.py
  python3 scripts/check_site.py --base origin/main          # also compare pages.json with base
  python3 scripts/check_site.py --base origin/main --layout-only   # pages.json must not change
  python3 scripts/check_site.py --no-guillemets --logs-root /workspace/growth
Exit code 0 when nothing fails, 1 otherwise. Warnings never fail.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGES_JSON = ROOT / "content" / "pages.json"
ORIGIN = "https://www.planetaruleta.com"
MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MONTH_LOOKUP = {}
for _i, _m in enumerate(MONTHS_ES, 1):
    MONTH_LOOKUP[_m] = _i
for _i, _m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1):
    MONTH_LOOKUP[_m] = _i
for _i, _m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                         "septiembre", "octubre", "noviembre", "diciembre"], 1):
    MONTH_LOOKUP[_m] = _i
VISIBLE_RE = re.compile(r"^Revisado el (\d{1,2}) (" + "|".join(MONTHS_ES) + r") (\d{4})$")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BLOCK = {"p", "div", "li", "ul", "ol", "br", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "td", "th", "table",
         "thead", "tbody", "section", "article", "aside", "details", "summary", "header", "footer", "nav", "main",
         "dd", "dt", "dl", "blockquote", "figure", "figcaption", "form", "hr"}
OPEN_GUILLEMET, CLOSE_GUILLEMET = "\u00ab", "\u00bb"  # written as escapes so this file is clean itself
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Report:
    def __init__(self) -> None:
        self.fails: list[tuple[str, str]] = []
        self.warns: list[tuple[str, str]] = []
        self.info: list[tuple[str, str]] = []

    def fail(self, check: str, msg: str) -> None:
        self.fails.append((check, msg))

    def warn(self, check: str, msg: str) -> None:
        self.warns.append((check, msg))

    def note(self, check: str, msg: str) -> None:
        self.info.append((check, msg))


# ---------------------------------------------------------------- dates

def parse_date(text: str) -> date | None:
    """ISO, '2 Dec 2026', '2 dic 2026', '2 de diciembre de 2026'."""
    text = text.strip()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = re.search(r"(\d{1,2})\s+(?:de\s+)?([A-Za-zñÑ]+)\.?\s+(?:de\s+)?(\d{4})", text)
    if m:
        mon = MONTH_LOOKUP.get(m.group(2).lower())
        if mon:
            try:
                return date(int(m.group(3)), mon, int(m.group(1)))
            except ValueError:
                return None
    return None


def visible_line(d: date) -> str:
    return f"Revisado el {d.day} {MONTHS_ES[d.month - 1]} {d.year}"


# ---------------------------------------------------------------- html parsing

class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.canonicals: list[str] = []
        self.robots: list[str] = []
        self.jsonld: list[str] = []
        self._ld: list[str] | None = None
        self.links: list[tuple[str, bool]] = []  # (href, in_body_content)
        self.ids: set[str] = set()
        self.text: list[str] = []
        self.folded_text: list[str] = []
        self.closed: list[bool] = []  # one entry per open <details>: True when it has no open attribute
        self.reviewed: list[dict] = []
        self._rev_depth: int | None = None
        self.title = ""
        self._in_title = False

    def _skip(self) -> bool:
        return any(t in ("script", "style", "noscript", "template", "head") for t in self.stack)

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        if tag == "meta" and a.get("name", "").lower() == "robots":
            self.robots.append(a.get("content", ""))
        if tag == "a" and "href" in a:
            chrome = any(t in ("nav", "header", "footer") for t in self.stack)
            self.links.append((a["href"], not chrome))
        if tag == "title":
            self._in_title = True
        if tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._ld = []
        if "data-reviewed" in a and self._rev_depth is None:
            self.reviewed.append({"text": "", "time": []})
            self._rev_depth = len(self.stack) + (0 if tag in VOID else 1)
        if tag == "time" and self._rev_depth is not None and self.reviewed:
            self.reviewed[-1]["time"].append(a.get("datetime", ""))
        if tag in BLOCK:
            self._gap()
        if tag == "details":
            self.closed.append("open" not in a)
        if tag not in VOID:
            self.stack.append(tag)

    def _gap(self):
        if not self._skip():
            (self.folded_text if any(self.closed) else self.text).append(" ")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._ld is not None:
            self.jsonld.append("".join(self._ld))
            self._ld = None
        if tag in BLOCK:
            self._gap()
        if tag == "details" and self.closed:
            self.closed.pop()
        if tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                if t == tag:
                    break
        if self._rev_depth is not None and len(self.stack) < self._rev_depth:
            self._rev_depth = None

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
            return
        if self._in_title:
            self.title += data
        if self._rev_depth is not None and self.reviewed:
            self.reviewed[-1]["text"] += data
        if not self._skip():
            (self.folded_text if any(self.closed) else self.text).append(data)


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", html.unescape(text))
    return re.sub(r"\s+", " ", text).strip()


def strip_tags(text: str) -> str:
    """Drop tags the way the page parser reads text: block tags separate words, inline tags do not."""
    text = re.sub(r"</?(?:" + "|".join(sorted(BLOCK)) + r")\b[^>]*>", " ", text, flags=re.I)
    return norm(re.sub(r"<[^>]+>", "", text))


class Page:
    def __init__(self, path: str, file: Path) -> None:
        self.path = path
        self.file = file
        self.raw = file.read_text(encoding="utf-8")
        p = PageParser()
        p.feed(self.raw)
        p.close()
        self.p = p
        self.blocks: list[object] = []
        self.ld_errors: list[str] = []
        for i, block in enumerate(p.jsonld):
            try:
                self.blocks.append(json.loads(block))
            except Exception as exc:  # noqa: BLE001
                self.ld_errors.append(f"block {i + 1}: {exc}")
        self.visible = norm("".join(p.text))
        self.folded = norm("".join(p.folded_text))

    def nodes(self):
        def walk(x):
            if isinstance(x, dict):
                yield x
                for v in x.values():
                    yield from walk(v)
            elif isinstance(x, list):
                for v in x:
                    yield from walk(v)
        for b in self.blocks:
            yield from walk(b)

    def types(self) -> list[str]:
        out = set()
        for n in self.nodes():
            t = n.get("@type")
            if isinstance(t, str):
                out.add(t)
            elif isinstance(t, list):
                out.update(x for x in t if isinstance(x, str))
        return sorted(out)

    def values(self, key: str) -> list[str]:
        return [str(n[key]) for n in self.nodes() if key in n and isinstance(n[key], (str, int))]


# ---------------------------------------------------------------- helpers

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_to_file(root: Path, url_path: str) -> Path | None:
    p = unquote(url_path)
    if not p.startswith("/"):
        return None
    if p.endswith("/"):
        cand = root / p.lstrip("/") / "index.html"
        return cand if cand.is_file() else None
    cand = root / p.lstrip("/")
    if cand.is_file():
        return cand
    for alt in (cand / "index.html", cand.with_name(cand.name + ".html")):
        if alt.is_file():
            return alt
    return None


def sitemap_entries(root: Path) -> dict[str, str]:
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(root / "sitemap.xml")
    out: dict[str, str] = {}
    for u in tree.getroot().findall("s:url", ns):
        loc = (u.findtext("s:loc", default="", namespaces=ns) or "").strip()
        lm = (u.findtext("s:lastmod", default="", namespaces=ns) or "").strip()
        out[loc] = lm
    return out


# ---------------------------------------------------------------- checks

def check_sitemap(root, rec, report, pages_json, entries):
    names = set()
    for loc in entries:
        if not loc.startswith(ORIGIN):
            report.fail("sitemap", f"{loc}: not on {ORIGIN}")
            continue
        names.add(urlsplit(loc).path)
    keys = set(pages_json["pages"])
    for extra in sorted(names - keys):
        report.fail("sitemap", f"{extra}: in sitemap.xml but not in content/pages.json")
    for miss in sorted(keys - names):
        report.fail("sitemap", f"{miss}: in content/pages.json but not in sitemap.xml")
    for path in sorted(keys):
        f = path_to_file(root, path)
        if f is None:
            report.fail("sitemap", f"{path}: no file")
        elif f.relative_to(root).as_posix() != pages_json["pages"][path].get("file"):
            report.fail("sitemap", f"{path}: file recorded as {pages_json['pages'][path].get('file')}, found {f.relative_to(root).as_posix()}")
    report.note("sitemap", f"{len(entries)} URLs in sitemap.xml, {len(keys)} in pages.json")


def check_page_basics(page: Page, rec: dict, report: Report):
    path = page.path
    want = ORIGIN + path
    if page.p.canonicals != [want]:
        report.fail("canonical", f"{path}: canonical {page.p.canonicals} (want [{want}])")
    if page.p.robots:
        report.fail("robots", f"{path}: robots meta present {page.p.robots}")
    for err in page.ld_errors:
        report.fail("jsonld", f"{path}: JSON-LD {err}")
    have = set(page.types())
    base = set(rec.get("jsonld_types", []))
    if base - have:
        report.fail("jsonld", f"{path}: JSON-LD lost types {sorted(base - have)} (recorded {sorted(base)}, found {sorted(have)})")
    if have - base:
        report.warn("jsonld", f"{path}: JSON-LD has new types {sorted(have - base)} not in pages.json")


def check_dates(page: Page, rec: dict, lastmod: str, today: date, report: Report, logs_root: Path):
    path = page.path
    dms = page.values("dateModified")
    dps = page.values("datePublished")
    for v in dms + dps:
        if not ISO_RE.match(v):
            report.fail("dates", f"{path}: JSON-LD date {v!r} is not YYYY-MM-DD")
    if dms and lastmod not in dms:
        report.fail("dates", f"{path}: sitemap lastmod {lastmod} differs from dateModified {sorted(set(dms))} (R-AW(1))")
    if len(set(dms)) > 1:
        report.fail("dates", f"{path}: several different dateModified values {sorted(set(dms))}")
    if dms and dps and max(dps) > min(dms):
        report.fail("dates", f"{path}: datePublished {max(dps)} is after dateModified {min(dms)}")

    marked = page.p.reviewed
    reread = rec.get("reread")
    if not reread:
        if marked:
            report.fail("dates", f"{path}: visible review line present but pages.json has no reread (R-BD(2))")
        if lastmod != rec.get("legacy_lastmod"):
            report.fail("dates", f"{path}: lastmod {lastmod} != legacy_lastmod {rec.get('legacy_lastmod')} and no reread is logged")
        legacy = rec.get("legacy_date_modified")
        if legacy is None and dms:
            report.fail("dates", f"{path}: JSON-LD has dateModified {sorted(set(dms))} but pages.json records none")
        if legacy is not None and set(dms) != {legacy}:
            report.fail("dates", f"{path}: dateModified {sorted(set(dms)) or 'none'} != legacy_date_modified {legacy} and no reread is logged")
        return

    # page with a logged re-read
    d_str = reread.get("date", "")
    d = parse_date(d_str) if ISO_RE.match(d_str or "") else None
    if d is None:
        report.fail("dates", f"{path}: reread.date {d_str!r} is not YYYY-MM-DD")
        return
    iso = d.isoformat()
    if d > today:
        report.fail("dates", f"{path}: reread.date {iso} is after today {today}")
    if dps and iso < max(dps):
        report.fail("dates", f"{path}: reread.date {iso} is before datePublished {max(dps)}")
    if set(dms) != {iso}:
        report.fail("dates", f"{path}: JSON-LD dateModified {sorted(set(dms)) or 'none'} != reread.date {iso}")
    if lastmod != iso:
        report.fail("dates", f"{path}: sitemap lastmod {lastmod} != reread.date {iso}")
    if len(marked) != 1:
        report.fail("dates", f"{path}: want exactly one data-reviewed line, found {len(marked)}")
    else:
        text = norm(marked[0]["text"])
        times = marked[0]["time"]
        if text != visible_line(d):
            report.fail("dates", f"{path}: visible line {text!r} != {visible_line(d)!r}")
        if times != [iso]:
            report.fail("dates", f"{path}: <time datetime> {times} != [{iso!r}]")
    logp = reread.get("log")
    if not logp or not reread.get("log_sha256"):
        report.fail("dates", f"{path}: reread needs log and log_sha256")
        return
    lf = Path(logp) if Path(logp).is_absolute() else logs_root / logp
    if not lf.is_file():
        report.fail("dates", f"{path}: re-read log not found: {lf}")
        return
    if sha256_file(lf) != reread["log_sha256"]:
        report.fail("dates", f"{path}: log sha256 {sha256_file(lf)[:8]} != recorded {reread['log_sha256'][:8]}")
    m = re.search(r"(?im)^\W*(?:date|fecha)\W*[:：]\s*(.+)$", lf.read_text(encoding="utf-8", errors="replace"))
    ld = parse_date(m.group(1)) if m else None
    if ld is None:
        report.fail("dates", f"{path}: log has no readable 'Date:' line")
    elif ld != d:
        report.fail("dates", f"{path}: log date {ld} != reread.date {iso}")


def faq_pairs(page: Page):
    for n in page.nodes():
        t = n.get("@type")
        if t == "Question" or (isinstance(t, list) and "Question" in t):
            name = n.get("name", "")
            ans = n.get("acceptedAnswer", {})
            text = ans.get("text", "") if isinstance(ans, dict) else ""
            yield strip_tags(str(name)), strip_tags(str(text))


def check_faq(page: Page, report: Report):
    n = 0
    folded = 0
    for q, a in faq_pairs(page):
        n += 1
        for label, s in (("question", q), ("answer", a)):
            if not s:
                report.fail("faq", f"{page.path}: empty FAQ {label}")
            elif s in page.visible:
                continue
            elif s in page.folded:
                folded += 1
            else:
                report.fail("faq", f"{page.path}: FAQ {label} not in visible text: {s[:70]!r}")
    if folded:
        report.warn("faq", f"{page.path}: {folded} FAQ questions or answers sit only inside closed folds (<details>)")
    return n


def resolve_link(root: Path, page_path: str, href: str):
    href = href.strip()
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "data:", "sms:")):
        return None
    url, frag = urldefrag(href)
    parts = urlsplit(url)
    if parts.scheme in ("http", "https"):
        if parts.netloc.lower() not in ("www.planetaruleta.com", "planetaruleta.com"):
            return None
        target = parts.path or "/"
    elif parts.scheme:
        return None
    elif url.startswith("//"):
        return None
    elif not url:
        target = page_path
    elif url.startswith("/"):
        target = parts.path
    else:
        base = page_path if page_path.endswith("/") else page_path.rsplit("/", 1)[0] + "/"
        segs = []
        for s in (base + parts.path).split("/"):
            if s == "..":
                if segs:
                    segs.pop()
            elif s != ".":
                segs.append(s)
        target = "/".join(segs)
        if not target.startswith("/"):
            target = "/" + target
    return target, frag


def check_links(root, pages: dict[str, Page], report: Report, enforce: bool):
    inbody: dict[str, set[str]] = {p: set() for p in pages}
    anywhere: dict[str, set[str]] = {p: set() for p in pages}
    id_cache: dict[Path, set[str]] = {}
    broken = 0
    for path, page in pages.items():
        for href, in_body in page.p.links:
            r = resolve_link(root, path, href)
            if r is None:
                continue
            target, frag = r
            f = path_to_file(root, target)
            if f is None:
                broken += 1
                report.fail("links", f"{path}: link {href!r} resolves to no file")
                continue
            tp = "/" + f.relative_to(root).as_posix()
            tp = tp[: -len("index.html")] if tp.endswith("/index.html") else tp
            if tp in pages and tp != path:
                anywhere[tp].add(path)
                if in_body:
                    inbody[tp].add(path)
            if frag and f.suffix == ".html":
                if f not in id_cache:
                    pp = pages[tp].p if tp in pages else None
                    if pp is None:
                        pp = PageParser()
                        pp.feed(f.read_text(encoding="utf-8"))
                    id_cache[f] = pp.ids
                if unquote(frag) not in id_cache[f] and frag not in id_cache[f]:
                    broken += 1
                    report.fail("links", f"{path}: link {href!r} points to a missing anchor #{frag}")
    rows = []
    for path in sorted(pages):
        rows.append((len(inbody[path]), len(anywhere[path]), path))
    report.note("links", f"{broken} broken links; inlinks (pages linking from body content / from anywhere):")
    for body_n, all_n, path in sorted(rows):
        flag = ""
        want = 8 if path.startswith("/mesa/") and path != "/mesa/" else 3
        if body_n < want:
            flag = f"  below target {want}"
            if enforce:
                report.fail("links", f"{path}: {body_n} body inlinks, target {want}")
        report.note("links", f"  {body_n:>2} / {all_n:>2}  {path}{flag}")


def count_guillemets(root: Path, report: Report, enforce: bool):
    public, internal = [], []
    for f in sorted(root.rglob("*")):
        if not f.is_file() or ".git" in f.parts:
            continue
        rel = f.relative_to(root)
        if rel.parts[0] in ("docs",) or rel.parts[0].startswith("."):
            continue
        if f.suffix not in (".html", ".txt", ".xml", ".css", ".js", ".json", ".py", ".md"):
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        n = text.count(OPEN_GUILLEMET) + text.count(CLOSE_GUILLEMET)
        if n == 0:
            continue
        (internal if rel.parts[0] in ("scripts", "content") or f.suffix in (".py", ".json", ".md") else public).append((rel.as_posix(), n))
    pub_total = sum(n for _, n in public)
    report.note("guillemets", f"{pub_total} marks (a pair is two marks) in {len(public)} public files; {sum(n for _, n in internal)} in {len(internal)} generator/content/doc files")
    if enforce and (public or internal):
        for name, n in public + internal:
            report.fail("guillemets", f"{name}: {n} guillemet marks")


def check_generators(root: Path, report: Report):
    for script in ("render_senales.py", "render_novedades.py", "render_llms_full.py"):
        f = root / "scripts" / script
        if not f.is_file():
            continue
        r = subprocess.run([sys.executable, str(f), "--check"], cwd=root, capture_output=True, text=True)
        if r.returncode != 0:
            report.fail("generators", f"scripts/{script} --check exited {r.returncode}: {(r.stdout + r.stderr).strip()[:200]}")
        else:
            report.note("generators", f"scripts/{script} --check ok")


def git_show(root: Path, ref: str, rel: str) -> str | None:
    r = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=root, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def check_base(root: Path, ref: str, pages_json: dict, layout_only: bool, report: Report):
    raw = git_show(root, ref, "content/pages.json")
    if raw is None:
        report.warn("base", f"{ref} has no content/pages.json (first version, nothing to compare)")
        return
    base = json.loads(raw)
    if layout_only and base != pages_json:
        report.fail("base", "layout-only PR, but content/pages.json differs from " + ref)
    for path, rec in pages_json["pages"].items():
        b = base["pages"].get(path)
        if b is None:
            continue
        if rec.get("reread") != b.get("reread"):
            new = rec.get("reread") or {}
            old = b.get("reread") or {}
            if not new:
                report.fail("base", f"{path}: reread removed")
            elif new.get("log_sha256") == old.get("log_sha256"):
                report.fail("base", f"{path}: reread changed without a new log")
            else:
                report.note("base", f"{path}: reread moved {old.get('date')} -> {new.get('date')} with a new log")
        for k in ("legacy_date_modified", "legacy_lastmod"):
            if rec.get(k) != b.get(k):
                report.fail("base", f"{path}: {k} changed {b.get(k)} -> {rec.get(k)}; legacy dates never move")


# ---------------------------------------------------------------- main

def run(root: Path, args) -> Report:
    report = Report()
    pj_path = root / "content" / "pages.json"
    try:
        pages_json = json.loads(pj_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        report.fail("pages.json", f"cannot read content/pages.json: {exc}")
        return report
    entries = sitemap_entries(root)
    check_sitemap(root, None, report, pages_json, entries)
    pages: dict[str, Page] = {}
    today = date.fromisoformat(args.today) if args.today else date.today()
    logs_root = Path(args.logs_root) if args.logs_root else root
    faq_total = 0
    for path, rec in sorted(pages_json["pages"].items()):
        f = root / rec.get("file", "")
        if not f.is_file():
            continue
        page = Page(path, f)
        pages[path] = page
        check_page_basics(page, rec, report)
        lastmod = entries.get(ORIGIN + path, "")
        check_dates(page, rec, lastmod, today, report, logs_root)
        faq_total += check_faq(page, report)
    report.note("faq", f"{faq_total} FAQ questions checked against visible text")
    check_links(root, pages, report, args.enforce_inlinks)
    count_guillemets(root, report, args.no_guillemets)
    if not args.no_generators:
        check_generators(root, report)
    if args.base:
        check_base(root, args.base, pages_json, args.layout_only, report)
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help="repository root (default: this repo)")
    ap.add_argument("--base", help="git ref to compare content/pages.json with, for example origin/main")
    ap.add_argument("--layout-only", action="store_true", help="fail if content/pages.json differs from --base")
    ap.add_argument("--today", help="YYYY-MM-DD, the latest date a re-read may carry (default: today)")
    ap.add_argument("--logs-root", help="folder that re-read log paths are relative to (default: repo root)")
    ap.add_argument("--no-guillemets", action="store_true", help="fail on any guillemet mark in the repo")
    ap.add_argument("--enforce-inlinks", action="store_true", help="fail when a page is below the inlink target")
    ap.add_argument("--no-generators", action="store_true", help="skip the render scripts' --check")
    ap.add_argument("--quiet", action="store_true", help="print only failures and warnings")
    args = ap.parse_args(argv)
    report = run(Path(args.root).resolve(), args)
    if not args.quiet:
        for check, msg in report.info:
            print(f"info  [{check}] {msg}")
    for check, msg in report.warns:
        print(f"WARN  [{check}] {msg}")
    for check, msg in report.fails:
        print(f"FAIL  [{check}] {msg}")
    print(f"{len(report.fails)} failed, {len(report.warns)} warnings")
    return 1 if report.fails else 0


if __name__ == "__main__":
    sys.exit(main())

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
  guillemets  counts of the guillemet marks in public files and in content json fields that reach output (fails only with --no-guillemets)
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
Hand-written review lines (no data-reviewed marker) are read too: the text block between the first
<h1> and the first <h2> that starts with "Revisado el D mes AAAA" (or revisado / actualizado). Without a
reread its date must equal legacy_visible_header (a frozen copy, null when the page has none); with a
reread it must equal reread.date.

Page types (optional "type" in pages.json, default "page"):
  page  the rule above.
  feed  a page whose date is written by a generator from its newest item (today /actualidad/, through
        scripts/render_senales.py). It is exempt from the re-read rule: no reread, and its dateModified may
        move with the feed. It is still checked for equality: JSON-LD dateModified, sitemap lastmod and any
        visible review line (marked or hand-written) must all be the same date, not after today and not
        before datePublished. render_senales.py --check (the generators check) confirms the generator wrote it.
The two hand-dated lines in llms.txt are frozen in pages.json under "llms_txt" ({url, kind, dates}); see
check_llms_txt below.

The visible line is the one element marked data-reviewed, for example
  <p class="fecha" data-reviewed><time datetime="2026-12-02">Revisado el 2 dic 2026</time></p>
Hand-written bylines on existing pages carry no marker and are not touched.

Usage:
  python3 scripts/check_site.py
  python3 scripts/check_site.py --base origin/main          # also compare pages.json with base
  python3 scripts/check_site.py --base origin/main --layout-only   # pages.json must not change
  python3 scripts/check_site.py --base origin/main --require-base --no-guillemets --logs-root /workspace/growth   # merge gate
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
LONG_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
               "septiembre", "octubre", "noviembre", "diciembre"]
MONTH_LOOKUP = {}
for _i, _m in enumerate(MONTHS_ES, 1):
    MONTH_LOOKUP[_m] = _i
for _i, _m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1):
    MONTH_LOOKUP[_m] = _i
for _i, _m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                         "septiembre", "octubre", "noviembre", "diciembre"], 1):
    MONTH_LOOKUP[_m] = _i
VISIBLE_RE = re.compile(r"^Revisado el (\d{1,2}) (" + "|".join(MONTHS_ES) + r") (\d{4})$")
HEADER_RE = re.compile(r"(?i)^(revisad[oa]s?|actualizad[oa])\s+(?:el\s+)?(\d{1,2}\s+(?:de\s+)?[a-zñ]+\.?\s+(?:de\s+)?\d{4})")
PAGE_TYPES = {"page", "feed"}
FEED_PAGES = {"/actualidad/"}  # the only page whose date a generator writes (Peter, Q3); a new feed needs a ruling
# PR 1A URL moves. Historical re-read logs and origin/main pages.json still use the old paths.
PATH_MOVES = {
    "/mesa/": "/casinos/",
    "/mesa/rainbet/": "/casinos/rainbet/",
    "/mesa/shuffle/": "/casinos/shuffle/",
    "/mesa/stake/": "/casinos/stake/",
    "/mesa/cloudbet/": "/casinos/cloudbet/",
    "/mesa/roobet/": "/casinos/roobet/",
    "/mesa/duelbits/": "/casinos/duelbits/",
    "/senales/": "/actualidad/",
    "/guias/slots/": "/slots/",
    "/guias/gates-of-olympus/": "/slots/gates-of-olympus/",
    "/guias/sweet-bonanza/": "/slots/sweet-bonanza/",
    "/guias/jokers-jewels/": "/slots/jokers-jewels/",
}
NEW_TO_OLD = {new: old for old, new in PATH_MOVES.items()}
REDIRECT_STUBS = tuple(PATH_MOVES)
OLD_PATH_RE = re.compile(
    r"/mesa(?:/|$)|/senales(?:/|$)|/guias/slots(?:/|$)|/guias/gates-of-olympus(?:/|$)|"
    r"/guias/sweet-bonanza(?:/|$)|/guias/jokers-jewels(?:/|$)"
)
LLMS_KINDS = {"page", "stamps"}
LLMS_DATE_RE = re.compile(r"(?i)\b\d{1,2}\s+(?:de\s+)?[a-zñ]{3,10}\.?\s+(?:de\s+)?\d{4}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{4}\b")
LLMS_URL_RE = re.compile(r"\(" + re.escape(ORIGIN) + r"(/[^)\s]*)\)")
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


def today_il() -> date:
    """Today in Israel (the review day is an Israel day, rereads README); falls back to the machine date."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Asia/Jerusalem")).date()
    except Exception:  # noqa: BLE001
        return date.today()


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
        self.zone_chunks: list[str] = []  # text blocks between the first <h1> and the first <h2>, outside data-reviewed
        self._zone = False
        self._zone_done = False
        self._chunk = ""
        self.marker_hidden: list[str] = []  # data-reviewed elements that are hidden from readers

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
        if tag in BLOCK or tag == "h2":
            self._flush_chunk()
        if tag == "h1" and not self._zone_done:
            self._zone = True
        if tag == "h2" and self._zone:
            self._zone, self._zone_done = False, True
        if "data-reviewed" in a and self._rev_depth is None:
            if "hidden" in a or a.get("aria-hidden", "").lower() == "true" or re.search(
                    r"display\s*:\s*none|visibility\s*:\s*hidden", a.get("style", ""), re.I):
                self.marker_hidden.append(tag)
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

    def _flush_chunk(self) -> None:
        if self._zone and self._chunk.strip():
            self.zone_chunks.append(re.sub(r"\s+", " ", self._chunk).strip())
        self._chunk = ""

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
            self._flush_chunk()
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
        elif self._zone and not self._skip():
            self._chunk += data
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

    def header_dates(self) -> list[str]:
        """ISO dates of unmarked page-level review lines: a text block between the first h1 and the first h2
        that starts with 'Revisado/Actualizado [el] D mes AAAA' (the hand-written bylines of the live site)."""
        out = []
        for c in self.p.zone_chunks:
            m = HEADER_RE.match(c)
            d = parse_date(m.group(2)) if m else None
            if d:
                out.append(d.isoformat())
        return out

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


DUP_LOCS: list[str] = []


def sitemap_entries(root: Path) -> dict[str, str]:
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(root / "sitemap.xml")
    out: dict[str, str] = {}
    for u in tree.getroot().findall("s:url", ns):
        loc = (u.findtext("s:loc", default="", namespaces=ns) or "").strip()
        lm = (u.findtext("s:lastmod", default="", namespaces=ns) or "").strip()
        if loc in out:
            DUP_LOCS.append(loc)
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
    for loc in sorted(set(DUP_LOCS)):
        report.fail("sitemap", f"{loc}: listed more than once in sitemap.xml")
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


def check_feed_dates(page: Page, rec: dict, lastmod: str, today: date, report: Report,
                     dms: list[str], dps: list[str], marked: list, header: list[str]):
    """A feed page: exempt from the re-read rule, but every date it shows must be the same date."""
    path = page.path
    if rec.get("reread"):
        report.fail("dates", f"{path}: a feed page carries no reread; its date comes from the generator, not from a re-read")
    if len(set(dms)) != 1:
        report.fail("dates", f"{path}: a feed page needs exactly one dateModified value, found {sorted(set(dms)) or 'none'}")
        return
    dm = dms[0]
    d = parse_date(dm) if ISO_RE.match(dm) else None
    if d is None:
        return
    if d > today:
        report.fail("dates", f"{path}: feed dateModified {dm} is after today {today}")
    if dps and dm < max(dps):
        report.fail("dates", f"{path}: feed dateModified {dm} is before datePublished {max(dps)}")
    # lastmod == dateModified is already failed above (R-AW(1)) for every page type
    for h in header:
        if h != dm:
            report.fail("dates", f"{path}: hand-written review line dated {h} != dateModified {dm}")
    if len(marked) > 1:
        report.fail("dates", f"{path}: want at most one data-reviewed line, found {len(marked)}")
    for m in marked:
        want = visible_line(d).replace("Revisado el", "Actualizado el", 1)
        if norm(m["text"]) != want:
            report.fail("dates", f"{path}: feed visible line {norm(m['text'])!r} != {want!r} (a feed is updated, not reviewed)")
        if m["time"] != [dm]:
            report.fail("dates", f"{path}: <time datetime> {m['time']} != [{dm!r}]")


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
    for tag in page.p.marker_hidden:
        report.fail("dates", f"{path}: the data-reviewed <{tag}> is hidden from readers")
    header = sorted(set(page.header_dates()))
    ptype = rec.get("type", "page")
    if ptype not in PAGE_TYPES:
        report.fail("dates", f"{path}: unknown type {ptype!r} in pages.json (want one of {sorted(PAGE_TYPES)})")
        return
    if ptype == "feed" and path not in FEED_PAGES:
        report.fail("dates", f"{path}: type feed is allowed only for {sorted(FEED_PAGES)}; this page needs a logged re-read")
        ptype = "page"
    if ptype == "feed":
        check_feed_dates(page, rec, lastmod, today, report, dms, dps, marked, header)
        return
    if not reread:
        want_hdr = [rec["legacy_visible_header"]] if rec.get("legacy_visible_header") else []
        if header != want_hdr:
            report.fail("dates", f"{path}: hand-written review line dated {header or 'none'} != legacy_visible_header "
                                 f"{want_hdr or 'none'} and no reread is logged (R-BD(2), A1)")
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
    for h in header:
        if h != iso:
            report.fail("dates", f"{path}: hand-written review line dated {h} left beside reread.date {iso}; "
                                 "the header moves with the re-read (A1)")
    if iso in (rec.get("legacy_date_modified"), rec.get("legacy_lastmod")):
        report.warn("dates", f"{path}: reread.date {iso} equals a legacy machine date; Ed&Comp reads the log to confirm "
                             "it is a real whole-page re-read and not a copy (R-BD(2))")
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
        want = visible_line(d)
        alt = f"Actualizado el {d.day} de {LONG_MONTHS[d.month - 1]} de {d.year}"
        if text != want and not (path.startswith("/casinos/") and text == alt):
            report.fail("dates", f"{path}: visible line {text!r} != {want!r}")
        if times != [iso]:
            report.fail("dates", f"{path}: <time datetime> {times} != [{iso!r}]")
    logp = reread.get("log")
    if not logp or not reread.get("log_sha256"):
        report.fail("dates", f"{path}: reread needs log and log_sha256")
        return
    lf = logs_root / logp
    try:
        lf.resolve().relative_to(logs_root.resolve())
    except ValueError:
        report.fail("dates", f"{path}: re-read log {logp!r} is outside --logs-root; log is a path relative to the logs folder")
        return
    if not lf.is_file():
        report.fail("dates", f"{path}: re-read log not found: {lf}")
        return
    if sha256_file(lf) != reread["log_sha256"]:
        report.fail("dates", f"{path}: log sha256 {sha256_file(lf)[:8]} != recorded {reread['log_sha256'][:8]}")
    log_text = lf.read_text(encoding="utf-8", errors="replace")
    pm = re.search(r"(?im)^\W*page\W*[:：]\s*(\S+)", log_text)
    if not pm:
        report.warn("dates", f"{path}: log has no 'Page: {path}' line")
    elif pm.group(1).strip("`*") != path and PATH_MOVES.get(pm.group(1).strip("`*")) != path:
        report.fail("dates", f"{path}: log is for page {pm.group(1)!r}, not {path}")
    sm = re.search(r"(?im)^\W*scope\W*[:：]\s*(.+)$", log_text)
    if not sm:
        report.warn("dates", f"{path}: log has no 'Scope: whole page' line")
    elif not re.match(r"(?i)\W*whole[- ]page\b", sm.group(1)):
        report.fail("dates", f"{path}: log scope is {sm.group(1).strip()!r}; only a whole-page re-read moves a page date")
    m = re.search(r"(?im)^\W*(?:date|fecha)\W*[:：]\s*(.+)$", log_text)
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
        want = 8 if path.startswith("/casinos/") and path != "/casinos/" else 3
        if body_n < want:
            flag = f"  below target {want}"
            if enforce:
                report.fail("links", f"{path}: {body_n} body inlinks, target {want}")
        report.note("links", f"  {body_n:>2} / {all_n:>2}  {path}{flag}")


# R-BB(4): the sweep counts content json only where the text reaches public output.
# Fields that render_novedades.py reads; its "source" fields and any other key are never printed.
NOVEDADES_OUTPUT_KEYS = ("date", "title", "href", "line")
# Content json that never reaches public output (pages.json is this script's own config;
# the intel pack is read only by render_senales.py for an assert on dates and expiry).
NON_OUTPUT_CONTENT = ("content/pages.json",)
NON_OUTPUT_CONTENT_DIRS = ("content/intel/",)


def _marks(text: str) -> int:
    return text.count(OPEN_GUILLEMET) + text.count(CLOSE_GUILLEMET)


def _strings(node) -> str:
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        return "\n".join(_strings(v) for v in node.values())
    if isinstance(node, list):
        return "\n".join(_strings(v) for v in node)
    return ""


def output_marks(rel: str, text: str) -> int:
    """Guillemet marks in a content json file that reach public output.

    content/novedades.json: only the fields render_novedades.py prints. content/intel/ and
    content/pages.json: none. Any other content json (senales.json, a new file) counts whole,
    so a new content file is public until it is classified here. Unparseable json counts whole."""
    if rel in NON_OUTPUT_CONTENT or rel.startswith(NON_OUTPUT_CONTENT_DIRS):
        return 0
    try:
        data = json.loads(text)  # decoded, so a mark written as a \u00ab escape is counted too
        if rel == "content/novedades.json":
            items = data.get("items")  # no "items" list: the renderer cannot run, so count the file whole below
            if isinstance(items, list):
                return sum(_marks(str(it.get(k, ""))) for it in items if isinstance(it, dict) for k in NOVEDADES_OUTPUT_KEYS)  # str(): render_novedades prints str(value)
        return _marks(_strings(data))
    except (ValueError, AttributeError):
        return _marks(text)


def decode_marks(text: str) -> str:
    """Entity and \\uXXXX forms of a guillemet decoded, so a mark a reader sees is a mark counted."""
    text = re.sub(r"\\u00(ab|bb)", lambda m: OPEN_GUILLEMET if m.group(1).lower() == "ab" else CLOSE_GUILLEMET, text, flags=re.I)
    return html.unescape(text)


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
        if f.suffix in (".html", ".xml"):
            text = decode_marks(text)  # &laquo; / &#171; / a \\u00ab inside JSON-LD render as a guillemet too
        n = output_marks(rel.as_posix(), text) if rel.parts[0] == "content" and f.suffix == ".json" else _marks(text)
        if n == 0:
            continue
        (internal if rel.parts[0] in ("scripts", "content") or f.suffix in (".py", ".json", ".md") else public).append((rel.as_posix(), n))
    pub_total = sum(n for _, n in public)
    report.note("guillemets", f"{pub_total} marks (a pair is two marks) in {len(public)} public files; {sum(n for _, n in internal)} in {len(internal)} generator/content/doc files")
    if enforce and (public or internal):
        for name, n in public + internal:
            report.fail("guillemets", f"{name}: {n} guillemet marks")


def llms_date(text: str) -> date | None:
    """Any date a reader could take as a review, capture or calculation date: D mes AAAA, ISO, D/M/AAAA."""
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return parse_date(text)


def llms_dated_lines(root: Path) -> dict[str, list[str]] | None:
    """{page path: sorted ISO dates} for each llms.txt line that carries any date (revisado, recogido, capturada, ISO, D/M/AAAA)."""
    f = root / "llms.txt"
    if not f.is_file():
        return None
    out: dict[str, list[str]] = {}
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        dates = sorted({d.isoformat() for m in LLMS_DATE_RE.finditer(line) if (d := llms_date(m.group(0)))})
        if not dates:
            continue
        u = LLMS_URL_RE.search(line)
        out[u.group(1) if u else f"line {n}"] = dates
    return out


def check_llms_txt(root: Path, pages_json: dict, report: Report):
    """The hand-dated lines of llms.txt (Q4). Each is frozen in pages.json "llms_txt" as {url, kind, dates}.
    kind "page": the line carries the page's review date. kind "stamps": the dates are per-claim capture stamps.
    No reread on the page: the line's dates must equal the frozen dates. With a reread: a "page" line must
    equal reread.date; a "stamps" line may change but warns (Ed&Comp reads the log). A dated line that is not
    frozen, or a frozen line that has no date any more, fails when the page has no reread."""
    actual = llms_dated_lines(root)
    frozen = pages_json.get("llms_txt") or []
    if actual is None:
        if frozen:
            report.fail("llms", "pages.json lists llms_txt lines but llms.txt does not exist")
        return
    recs = pages_json.get("pages", {})
    seen = set()
    for e in frozen:
        url, kind, fdates = e.get("url"), e.get("kind"), e.get("dates")
        if url in seen or kind not in LLMS_KINDS or not url or not isinstance(fdates, list) or not fdates:
            report.fail("llms", f"llms_txt entry {e!r} is malformed (need url, kind in {sorted(LLMS_KINDS)}, dates)")
            continue
        seen.add(url)
        reread = (recs.get(url) or {}).get("reread")
        now = actual.get(url)
        if now is None:
            (report.warn if reread else report.fail)("llms", f"{url}: dated line missing from llms.txt (frozen {fdates})")
        elif reread and kind == "page":
            if now != [reread.get("date")]:
                report.fail("llms", f"{url}: llms.txt line dated {now} != reread.date {reread.get('date')}")
        elif reread:
            if now != sorted(fdates):
                report.warn("llms", f"{url}: llms.txt stamps changed {sorted(fdates)} -> {now}; Ed&Comp reads the log")
        elif now != sorted(fdates):
            report.fail("llms", f"{url}: llms.txt line dated {now} != frozen {sorted(fdates)} and no reread is logged")
    for url, dates in actual.items():
        if url not in seen:
            report.fail("llms", f"{url}: llms.txt carries a dated line {dates} that pages.json llms_txt does not freeze")
    report.note("llms", f"{len(actual)} dated llms.txt lines checked against pages.json")


def check_redirects(root: Path, pages_json: dict, entries: dict[str, str], report: Report):
    sitemap_paths = {urlsplit(loc).path for loc in entries}
    page_keys = set(pages_json.get("pages", {}))
    if "/casinos/" not in page_keys:
        return
    for old, new in PATH_MOVES.items():
        stub = root / old.strip("/") / "index.html"
        if not stub.is_file():
            report.fail("redirects", f"{old}: missing redirect stub")
            continue
        text = stub.read_text(encoding="utf-8")
        want_canon = f'<link rel="canonical" href="{ORIGIN}{new}" />'
        want_refresh = f'<meta http-equiv="refresh" content="0; url={ORIGIN}{new}" />'
        want_js = f'<script>location.replace("{new}" + location.hash);</script>'
        if want_canon not in text:
            report.fail("redirects", f"{old}: stub canonical is not {new}")
        if want_refresh not in text:
            report.fail("redirects", f"{old}: stub meta refresh is not {new}")
        if want_js not in text:
            report.fail("redirects", f"{old}: stub does not preserve the hash")
        if "pr-chrome:nav" in text or "pr-nav" in text:
            report.fail("redirects", f"{old}: stub must not carry the site nav")
        if old in page_keys:
            report.fail("redirects", f"{old}: stub must stay out of content/pages.json")
        if old in sitemap_paths:
            report.fail("redirects", f"{old}: stub must stay out of sitemap.xml")
        dest = path_to_file(root, new)
        if dest is None:
            report.fail("redirects", f"{old}: destination {new} has no file")
    report.note("redirects", f"{len(PATH_MOVES)} redirect stubs checked")


def check_old_paths(root: Path, report: Report):
    stub_files = {(root / old.strip("/") / "index.html").resolve() for old in REDIRECT_STUBS}
    skip_roots = {".git", "docs"}
    hits = 0
    for f in sorted(root.rglob("*")):
        if not f.is_file() or f.suffix not in {".html", ".xml", ".txt", ".json", ".js"}:
            continue
        rel = f.relative_to(root)
        if rel.parts[0] in skip_roots or rel.parts[0].startswith("."):
            continue
        if rel.parts[:2] == ("content", "reread"):
            continue
        if f.resolve() in stub_files:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if OLD_PATH_RE.search(text):
            hits += 1
            report.fail("redirects", f"{rel.as_posix()}: still mentions a moved path")
    if hits == 0:
        report.note("redirects", "no stray old paths outside the 12 stubs")


def check_generators(root: Path, report: Report):
    for script in ("render_senales.py", "render_novedades.py", "render_llms_full.py", "render_chrome.py", "render-mesa-fichas.py"):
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


def check_base(root: Path, ref: str, pages_json: dict, layout_only: bool, report: Report, require: bool = False):
    raw = git_show(root, ref, "content/pages.json")
    if raw is None:
        msg = f"{ref} has no content/pages.json (first version, nothing to compare)"
        (report.fail if require else report.warn)("base", msg)
        return
    base = json.loads(raw)
    if layout_only and base != pages_json:
        report.fail("base", "layout-only PR, but content/pages.json differs from " + ref)
    for path, rec in pages_json["pages"].items():
        b = base["pages"].get(path) or base["pages"].get(NEW_TO_OLD.get(path, ""))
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
        for k in ("legacy_date_modified", "legacy_lastmod", "legacy_visible_header"):
            if rec.get(k) != b.get(k):
                report.fail("base", f"{path}: {k} changed {b.get(k)} -> {rec.get(k)}; legacy dates never move")
        if rec.get("type", "page") != b.get("type", "page"):
            report.fail("base", f"{path}: type changed {b.get('type', 'page')} -> {rec.get('type', 'page')}; "
                                "a page cannot leave the re-read rule in a layout or content PR")
    old_llms = {e.get("url"): e for e in base.get("llms_txt") or []}
    for e in pages_json.get("llms_txt") or []:
        o = old_llms.get(e.get("url")) or old_llms.get(NEW_TO_OLD.get(e.get("url"), ""))
        moved = (pages_json["pages"].get(e.get("url")) or {}).get("reread") != (base["pages"].get(e.get("url")) or {}).get("reread")
        if o is None and base.get("llms_txt") is not None:
            report.fail("base", f"{e.get('url')}: new llms_txt line frozen after the base")
        elif o is not None and (o.get("kind"), o.get("dates")) != (e.get("kind"), e.get("dates")) and not moved:
            report.fail("base", f"{e.get('url')}: llms_txt dates changed {o.get('dates')} -> {e.get('dates')} with no new reread")
        elif o is not None and o.get("url") != e.get("url") and PATH_MOVES.get(o.get("url")) != e.get("url"):
            report.fail("base", f"{e.get('url')}: llms_txt url changed from {o.get('url')} with no recorded move")


# ---------------------------------------------------------------- main

def run(root: Path, args) -> Report:
    report = Report()
    pj_path = root / "content" / "pages.json"
    try:
        pages_json = json.loads(pj_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        report.fail("pages.json", f"cannot read content/pages.json: {exc}")
        return report
    DUP_LOCS.clear()
    entries = sitemap_entries(root)
    check_sitemap(root, None, report, pages_json, entries)
    pages: dict[str, Page] = {}
    today = date.fromisoformat(args.today) if args.today else today_il()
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
    check_llms_txt(root, pages_json, report)
    check_links(root, pages, report, args.enforce_inlinks)
    check_redirects(root, pages_json, entries, report)
    check_old_paths(root, report)
    count_guillemets(root, report, args.no_guillemets)
    if not args.no_generators:
        check_generators(root, report)
    base = args.base
    if not base and getattr(args, "require_base", False):
        base = "origin/main"
    if base:
        check_base(root, base, pages_json, args.layout_only, report, getattr(args, "require_base", False))
    elif (root / ".git").exists():
        report.warn("base", "no --base given: legacy_* fields are not compared with the base branch; "
                            "the merge gate runs with --base origin/main --require-base")
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help="repository root (default: this repo)")
    ap.add_argument("--base", help="git ref to compare content/pages.json with, for example origin/main")
    ap.add_argument("--require-base", action="store_true",
                    help="merge gate: compare with --base (default origin/main) and fail when it cannot be read")
    ap.add_argument("--layout-only", action="store_true", help="fail if content/pages.json differs from --base")
    ap.add_argument("--today", help="YYYY-MM-DD, the latest date a re-read may carry (default: today)")
    ap.add_argument("--logs-root", help="folder that re-read log paths are relative to (default: repo root)")
    ap.add_argument("--no-guillemets", action="store_true", help="fail on any guillemet mark in public output (R-BB(4): content json only where it reaches output)")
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

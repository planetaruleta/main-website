#!/usr/bin/env python3
"""Render señales HTML from the shared public feed.

Source: content/senales.json (published copy only).
Order: fecha descending. Rows that share a fecha keep their order in that file.
Homepage: the first 3 non-expired rows (HOME_LIMIT). Archive (/actualidad/): the full list.

A row is expired when `expired` is true, or when `ends_at` (UTC) is at or before
the render clock. Expired rows stay in the archive with an EXPIRADA badge and
do not count toward the homepage. They are omitted from the /actualidad/ JSON-LD
ItemList; the remaining positions are numbered from 1. `ends_at` on the feed
must match the intel object. Set `expired: true` to publish the closed state
before that timestamp.

The intel pack (content/intel/homepage-offshore-wave1-2026-09-25.json) is the
claim record. Every ready id in senales_lead, senales_timeline, and senales_hold
must match this feed (id + fecha) before anything is written. Internal draft
paths are never rendered from that pack.

Usage:
  python3 scripts/render_senales.py
  python3 scripts/render_senales.py --check
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEED_PATH = ROOT / "content" / "senales.json"
INTEL_PATH = ROOT / "content" / "intel" / "homepage-offshore-wave1-2026-09-25.json"
HOME_PATH = ROOT / "index.html"
ARCHIVE_PATH = ROOT / "actualidad" / "index.html"
SITEMAP_PATH = ROOT / "sitemap.xml"

HOME_LIMIT = 3
FICHA_SLUGS = {
    "Rainbet": "rainbet",
    "Shuffle": "shuffle",
    "Stake": "stake",
    "Cloudbet": "cloudbet",
    "Roobet": "roobet",
    "Duelbits": "duelbits",
    "Goated": "goated",
}
MONTHS = (
    None,
    "ENE",
    "FEB",
    "MAR",
    "ABR",
    "MAY",
    "JUN",
    "JUL",
    "AGO",
    "SEP",
    "OCT",
    "NOV",
    "DIC",
)

HOME_START = "<!-- senales:home -->"
HOME_END = "<!-- /senales:home -->"
ARCHIVE_START = "<!-- senales:archive -->"
ARCHIVE_END = "<!-- /senales:archive -->"
JSONLD_RE = re.compile(
    r'(<script type="application/ld\+json" id="senales-ld">)(.*?)(</script>)',
    re.S,
)


def fecha_corta(iso: str) -> str:
    year, month, day = iso.split("-")
    if len(year) != 4:
        raise ValueError(f"bad fecha: {iso}")
    return f"{int(day):02d} {MONTHS[int(month)]}"


def esc(value: str) -> str:
    return html.escape(value, quote=False)


def esc_attr(value: str) -> str:
    return html.escape(value, quote=True)


def newest_first(items: list[dict]) -> list[dict]:
    """Stable sort: newest fecha first; equal fechas keep feed order."""
    return sorted(items, key=lambda item: item["fecha"], reverse=True)


def load_feed() -> list[dict]:
    data = json.loads(FEED_PATH.read_text())
    items = data["senales"]
    if not isinstance(items, list) or not items:
        raise SystemExit("content/senales.json has no señales")
    seen = set()
    for item in items:
        for key in ("id", "fecha", "kicker", "operador", "categoria", "titulo", "resumen", "fuentes_html"):
            if not item.get(key):
                raise SystemExit(f"{item.get('id', '?')} missing {key}")
        built = f"{item['operador']} · {item['categoria']}"
        if item["kicker"] != built:
            raise SystemExit(f"{item['id']} kicker {item['kicker']!r} != {built!r}")
        if item["id"] in seen:
            raise SystemExit(f"duplicate id {item['id']}")
        seen.add(item["id"])
        fecha_corta(item["fecha"])
        if item.get("ends_at"):
            parse_ends_at(item["ends_at"])
        if "expired" in item and item["expired"] is not True:
            raise SystemExit(f"{item['id']} expired must be true or omitted")
        blob = item["resumen"] + item["fuentes_html"] + item["titulo"]
        if "docs/" in blob or "docs\\drafts" in blob:
            raise SystemExit(f"{item['id']} contains an internal draft path")
    return items


def assert_matches_intel(items: list[dict]) -> None:
    intel = json.loads(INTEL_PATH.read_text())
    ready = []
    for key in ("senales_lead", "senales_timeline", "senales_hold"):
        for row in intel.get(key, []):
            if row.get("status") == "ready":
                ready.append(row)
    feed_by_id = {item["id"]: item for item in items}
    intel_by_id = {row["id"]: row for row in ready}
    if set(feed_by_id) != set(intel_by_id):
        missing = sorted(set(intel_by_id) - set(feed_by_id))
        extra = sorted(set(feed_by_id) - set(intel_by_id))
        raise SystemExit(
            "señales feed and intel pack diverged. "
            f"missing from feed: {missing or 'none'} extra in feed: {extra or 'none'}"
        )
    for item_id, item in feed_by_id.items():
        intel_row = intel_by_id[item_id]
        if item["fecha"] != intel_row["fecha"]:
            raise SystemExit(
                f"{item_id} fecha {item['fecha']} != intel {intel_row['fecha']}"
            )
        if item.get("ends_at") != intel_row.get("ends_at"):
            raise SystemExit(
                f"{item_id} ends_at feed {item.get('ends_at')!r} != intel {intel_row.get('ends_at')!r}"
            )
        if bool(item.get("expired")) != bool(intel_row.get("expired")):
            raise SystemExit(f"{item_id} expired flag does not match the intel pack")


def parse_ends_at(value: str) -> datetime:
    text = value.strip()
    if len(text) == 10:
        return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def is_expired(item: dict, now: datetime) -> bool:
    """Closed for the homepage. `expired: true` publishes that before `ends_at`."""
    if item.get("expired") is True:
        return True
    raw = item.get("ends_at")
    if not raw:
        return False
    return parse_ends_at(raw) <= now


def vencida_label(ends_at: str | None) -> str:
    if not ends_at:
        return ""
    day = parse_ends_at(ends_at).date().isoformat()
    return f"Vencida {fecha_corta(day)}"


def mark_expiry(items: list[dict], now: datetime) -> None:
    for item in items:
        item["_expired"] = is_expired(item, now)


def kicker_html(kicker: str) -> str:
    """Link the operator name when a mesa ficha exists. The rest of the kicker stays text.

    A kicker that names more than one ficha operator is left as text. There is
    no single-operator ficha link for a multi-operator señal.
    """
    name, sep, rest = kicker.partition(" · ")
    slug = FICHA_SLUGS.get(name)
    if not slug or not sep:
        return esc(kicker)
    if any(other != name and other in rest for other in FICHA_SLUGS):
        return esc(kicker)
    return f'<a href="/casinos/{esc_attr(slug)}/">{esc(name)}</a> · {esc(rest)}'


HELP_PHRASE = re.compile(
    r"\b(?:Busca ayuda seria de juego responsable|Busca ayuda de juego responsable|busca ayuda de juego responsable)\b"
)


def link_help_phrase(escaped: str) -> str:
    """Wrap the existing help phrase. The feed stays plain text."""
    return HELP_PHRASE.sub(
        lambda match: f'<a href="/juego-responsable/">{match.group(0)}</a>',
        escaped,
        count=1,
    )


def link_reader_phrases(escaped: str) -> str:
    """Turn the reader-facing Goated phrases into normal links. The feed stays plain text."""
    escaped = escaped.replace(
        "Guía de Goated",
        '<a href="/guias/goated-casino/">Guía de Goated</a>',
    )
    escaped = escaped.replace(
        "Página de Goated",
        '<a href="/casinos/goated/">Página de Goated</a>',
    )
    return escaped


def resumen_html(resumen: str, indent: str) -> str:
    """One paragraph per source line. A single-line resumen stays one paragraph."""
    parts = [part for part in resumen.split("\n") if part.strip()]
    if not parts:
        raise SystemExit("resumen is empty")
    return "\n".join(
        f'{indent}<p class="resumen">{link_reader_phrases(link_help_phrase(esc(part)))}</p>'
        for part in parts
    )


def expiry_html(item: dict) -> str:
    if not item.get("_expired"):
        return ""
    when = vencida_label(item.get("ends_at"))
    when_html = f'<span class="exp-when">{esc(when)}</span>' if when else ""
    return f'<p class="exp"><span class="exp-badge">EXPIRADA</span>{when_html}</p>'


def render_li(item: dict, heading: str) -> str:
    expired = ' class="is-expired"' if item.get("_expired") else ""
    lines = [
        f'          <li id="{esc_attr(item["id"])}"{expired}>',
        f'            <time datetime="{esc_attr(item["fecha"])}">{esc(fecha_corta(item["fecha"]))}</time>',
        "            <div>",
    ]
    badge = expiry_html(item)
    if badge:
        lines.append(f"              {badge}")
    lines.extend(
        [
            f'              <p class="kicker">{kicker_html(item["kicker"])}</p>',
            f'              <{heading}>{esc(item["titulo"])}</{heading}>',
            resumen_html(item["resumen"], "              "),
            f'              <p class="fuentes">{item["fuentes_html"]}</p>',
            "            </div>",
            "          </li>",
        ]
    )
    return "\n".join(lines)


def render_home(items: list[dict]) -> str:
    lead = items[0]
    rows = items[1:]
    numero = lead.get("numero") or ""
    numero_html = (
        f'          <p class="lead-num"><i>{esc(numero)}</i></p>\n' if numero else ""
    )
    lead_html = "\n".join(
        [
            '        <article class="lead" id="senal-lead">',
            numero_html.rstrip("\n"),
            f'          <div class="lead-body" id="{esc_attr(lead["id"])}">',
            (
                f'            <p class="kicker"><time datetime="{esc_attr(lead["fecha"])}">'
                f'{esc(fecha_corta(lead["fecha"]))}</time> · {kicker_html(lead["kicker"])}</p>'
            ),
            f'            <h3>{esc(lead["titulo"])}</h3>',
            resumen_html(lead["resumen"], "            "),
            f'            <p class="fuentes">{lead["fuentes_html"]}</p>',
            "          </div>",
            "        </article>",
        ]
    )
    # Drop the blank line when there is no numero block.
    if not numero:
        lead_html = lead_html.replace(
            '        <article class="lead" id="senal-lead">\n\n',
            '        <article class="lead" id="senal-lead">\n',
        )
    timeline = "\n".join(
        ['        <ol class="timeline">', *[render_li(item, "h3") for item in rows], "        </ol>"]
    )
    return lead_html + "\n\n" + timeline


def render_archive(items: list[dict]) -> str:
    """Live rows stay open. Expired rows sit in one closed <details>, text still in the HTML."""
    live = [item for item in items if not item.get("_expired")]
    expired = [item for item in items if item.get("_expired")]
    parts = [render_li(item, "h2") for item in live]
    if not expired:
        return "\n".join(parts)
    inner = "\n".join(render_li(item, "h2") for item in expired)
    count = len(expired)
    parts.append(
        "\n".join(
            [
                '          <li class="expired-fold">',
                '            <details class="fold" id="senales-expiradas">',
                "              <summary>",
                "                <h2>Actualidad expirada</h2>",
                f'                <span class="hint">{count} con la marca EXPIRADA, de la más nueva a la más vieja. El texto sigue en esta página.</span>',
                "              </summary>",
                '              <div class="fold-body">',
                '                <ol class="timeline">',
                inner,
                "                </ol>",
                "              </div>",
                "            </details>",
                "          </li>",
            ]
        )
    )
    return "\n".join(parts)


def itemlist_rows(items: list[dict]) -> list[dict]:
    """Live rows for the JSON-LD ItemList.

    The visible archive keeps expired rows (EXPIRADA badge). The ItemList does
    not: a closed señal must not occupy a position. Order is the archive order
    with those rows removed, and positions are assigned from 1.
    """
    return [item for item in items if not item.get("_expired")]


def render_jsonld(items: list[dict]) -> str:
    description = (
        "Lo último de los casinos cripto en Latinoamérica, con fecha: promos, términos de bono, "
        "cambios de lobby, KYC y sitios falsos. No es un pronóstico ni un tip. +18."
    )
    listed = itemlist_rows(items)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": "https://www.planetaruleta.com/#organization",
                "name": "Planeta Ruleta",
                "url": "https://www.planetaruleta.com/",
                "logo": "https://www.planetaruleta.com/img/logo-claro.png",
                "email": "planetaruleta@protonmail.com",
                "description": "Comunidad e inteligencia de casinos, en español. El día a día está en Telegram. No somos un casino.",
                "sameAs": ["https://t.me/planetaruleta"],
                "contactPoint": {
                    "@type": "ContactPoint",
                    "contactType": "consultas",
                    "email": "planetaruleta@protonmail.com",
                    "url": "https://t.me/planetaruleta",
                    "availableLanguage": "es",
                },
            },
            {
                "@type": "CollectionPage",
                "@id": "https://www.planetaruleta.com/actualidad/#webpage",
                "url": "https://www.planetaruleta.com/actualidad/",
                "name": "Actualidad de casinos cripto: promos y KYC | Planeta Ruleta",
                "description": description,
                "inLanguage": "es",
                "dateModified": collection_fecha(items),
                "isPartOf": {
                    "@type": "WebSite",
                    "@id": "https://www.planetaruleta.com/#website",
                    "name": "Planeta Ruleta",
                    "url": "https://www.planetaruleta.com/",
                },
                "about": {"@id": "https://www.planetaruleta.com/#organization"},
                "publisher": {"@id": "https://www.planetaruleta.com/#organization"},
                "breadcrumb": {"@id": "https://www.planetaruleta.com/actualidad/#breadcrumb"},
                "mainEntity": {
                    "@type": "ItemList",
                    "numberOfItems": len(listed),
                    "itemListOrder": "https://schema.org/ItemListOrderDescending",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": index,
                            "name": item["titulo"],
                            "url": f"https://www.planetaruleta.com/actualidad/#{item['id']}",
                        }
                        for index, item in enumerate(listed, start=1)
                    ],
                },
            },
            {
                "@type": "BreadcrumbList",
                "@id": "https://www.planetaruleta.com/actualidad/#breadcrumb",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "Inicio",
                        "item": "https://www.planetaruleta.com/",
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": "Actualidad",
                        "item": "https://www.planetaruleta.com/actualidad/",
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2)


def replace_marked(text: str, start: str, end: str, inner: str, label: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    replacement = f"{start}\n{inner}\n        {end}"
    new, count = pattern.subn(replacement, text, count=1)
    if count != 1:
        raise SystemExit(f"missing {label} markers")
    return new


def replace_jsonld(text: str, payload: str) -> str:
    indented = "\n".join(f"  {line}" if line else line for line in payload.splitlines())

    def repl(match: re.Match[str]) -> str:
        return f"{match.group(1)}\n{indented}\n  {match.group(3)}"

    new, count = JSONLD_RE.subn(repl, text, count=1)
    if count != 1:
        raise SystemExit("missing #senales-ld script")
    return new


def collection_fecha(items: list[dict]) -> str:
    """Newest fecha that still counts. An expired history row does not move it."""
    for item in items:
        if not item.get("_expired"):
            return item["fecha"]
    return items[0]["fecha"]


MONTHS_LARGO = (
    None,
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
MONTHS_CORTO = (
    None,
    "ene",
    "feb",
    "mar",
    "abr",
    "may",
    "jun",
    "jul",
    "ago",
    "sep",
    "oct",
    "nov",
    "dic",
)


def fecha_larga(iso: str) -> str:
    year, month, day = iso.split("-")
    return f"{int(day)} de {MONTHS_LARGO[int(month)]} de {year}"


def fecha_media(iso: str) -> str:
    year, month, day = iso.split("-")
    return f"{int(day)} {MONTHS_CORTO[int(month)]} {year}"


def replace_feed_dates(home_html: str, archive_html: str, sitemap_xml: str, fecha: str) -> tuple[str, str, str]:
    """Keep the /actualidad/ dateline and sitemap lastmod on the feed date.

    The homepage no longer repeats the señales block, so it has no feed date line.
    """
    home_new = home_html
    archive_pat = re.compile(
        r'Actualización más reciente, <time datetime="[^"]+">[^<]+</time>'
    )
    archive_new, archive_n = archive_pat.subn(
        f'Actualización más reciente, <time datetime="{fecha}">{fecha_larga(fecha)}</time>',
        archive_html,
        count=1,
    )
    if archive_n != 1:
        raise SystemExit("/actualidad/ is missing the Actualización más reciente dateline")
    sitemap_pat = re.compile(
        r"(<loc>https://www\.planetaruleta\.com/actualidad/</loc>\s*<lastmod>)[^<]+(</lastmod>)"
    )
    sitemap_new, sitemap_n = sitemap_pat.subn(rf"\g<1>{fecha}\2", sitemap_xml, count=1)
    if sitemap_n != 1:
        raise SystemExit("sitemap.xml is missing the /actualidad/ lastmod")
    return home_new, archive_new, sitemap_new


def assert_hero_matches_newest(home_html: str, newest: dict) -> None:
    match = re.search(
        r'class="ultima-meta">Última señal · <time datetime="([^"]+)">',
        home_html,
    )
    if not match:
        # The homepage no longer carries a separate chip: the newest señal is the
        # lead of the Señales section, which this script renders itself.
        return
    if match.group(1) != newest["fecha"]:
        raise SystemExit(
            "Última señal chip is "
            f"{match.group(1)} but the newest live señal is {newest['fecha']} ({newest['id']}). "
            "Expired rows do not count. Update the hero chip, then render again."
        )


def self_test_kicker() -> None:
    single = kicker_html("Rainbet · offshore · Bono · Declarado")
    if 'href="/casinos/rainbet/"' not in single:
        raise SystemExit("kicker self-test failed: single operator should link")
    multi = kicker_html("Stake · Shuffle · offshore · Bono · Declarado")
    if "<a " in multi or "/casinos/" in multi:
        raise SystemExit("kicker self-test failed: multi-operator kicker linked one ficha")
    if multi != "Stake · Shuffle · offshore · Bono · Declarado":
        raise SystemExit(f"kicker self-test failed: {multi!r}")
    paragraphs = resumen_html("Uno.\nDos.", "  ")
    if paragraphs != "  <p class=\"resumen\">Uno.</p>\n  <p class=\"resumen\">Dos.</p>":
        raise SystemExit(f"resumen self-test failed: {paragraphs!r}")
    if resumen_html("Solo.", "  ") != "  <p class=\"resumen\">Solo.</p>":
        raise SystemExit("resumen self-test failed: single line changed")


def self_test_sort() -> None:
    sample = [
        {"id": "older-same-day", "fecha": "2026-09-25"},
        {"id": "newest", "fecha": "2026-10-02"},
        {"id": "later-same-day", "fecha": "2026-09-25"},
        {"id": "middle", "fecha": "2026-09-28"},
    ]
    ordered = [item["id"] for item in newest_first(sample)]
    expect = ["newest", "middle", "older-same-day", "later-same-day"]
    if ordered != expect:
        raise SystemExit(f"sort self-test failed: {ordered}")


def self_test_expiry() -> None:
    now = datetime(2026, 10, 8, tzinfo=timezone.utc)
    later = datetime(2026, 10, 12, tzinfo=timezone.utc)
    live = {"id": "live", "fecha": "2026-10-05", "ends_at": "2026-10-20T00:00:00Z"}
    closed = {
        "id": "closed",
        "fecha": "2026-10-07",
        "ends_at": "2026-10-12T00:00:00Z",
        "expired": True,
    }
    past = {"id": "past", "fecha": "2026-10-01", "ends_at": "2026-10-02T00:00:00Z"}
    if is_expired(live, now) or not is_expired(closed, now) or not is_expired(past, now):
        raise SystemExit("expiry self-test failed on the October 8 clock")
    if not is_expired({"ends_at": "2026-10-12T00:00:00Z"}, later):
        raise SystemExit("expiry self-test failed: ends_at did not close the row")
    if is_expired({"ends_at": "2026-10-12T00:00:00Z"}, now):
        raise SystemExit("expiry self-test failed: a future ends_at closed early")
    if vencida_label("2026-10-12T00:00:00Z") != "Vencida 12 OCT":
        raise SystemExit("expiry self-test failed: badge date")
    ordered = newest_first([past, closed, live])
    mark_expiry(ordered, now)
    active = [item["id"] for item in ordered if not item["_expired"]]
    if active != ["live"]:
        raise SystemExit(f"expiry self-test failed: homepage pool {active}")
    for item, title in ((live, "Live"), (closed, "Closed"), (past, "Past")):
        item["titulo"] = title
    payload = json.loads(render_jsonld(ordered))
    page = next(node for node in payload["@graph"] if node["@type"] == "CollectionPage")
    item_list = page["mainEntity"]
    elements = item_list["itemListElement"]
    ids = [element["url"].rsplit("#", 1)[-1] for element in elements]
    positions = [element["position"] for element in elements]
    if item_list["numberOfItems"] != 1 or ids != ["live"] or positions != [1]:
        raise SystemExit(
            "expiry self-test failed: ItemList kept an expired row "
            f"({item_list['numberOfItems']} {list(zip(positions, ids))})"
        )
    if page["dateModified"] != "2026-10-05":
        raise SystemExit("expiry self-test failed: dateModified moved for an expired row")
    crumbs = next(node for node in payload["@graph"] if node["@type"] == "BreadcrumbList")
    crumb_positions = [element["position"] for element in crumbs["itemListElement"]]
    if crumb_positions != [1, 2]:
        raise SystemExit(f"expiry self-test failed: breadcrumb positions {crumb_positions}")


def build() -> tuple[str, str, list[dict], list[dict]]:
    self_test_sort()
    self_test_kicker()
    self_test_expiry()
    feed = load_feed()
    assert_matches_intel(feed)
    ordered = newest_first(feed)
    mark_expiry(ordered, datetime.now(timezone.utc))
    active = [item for item in ordered if not item.get("_expired")]
    if len(active) < HOME_LIMIT:
        raise SystemExit(f"need at least {HOME_LIMIT} live señales, found {len(active)}")
    home_items = active[:HOME_LIMIT]
    if len(home_items) != HOME_LIMIT:
        raise SystemExit("homepage slice did not cap at 3")
    if any(item.get("_expired") for item in home_items):
        raise SystemExit("expired señal counted toward the homepage")
    home_html = HOME_PATH.read_text()
    archive_html = ARCHIVE_PATH.read_text()
    # The hub eyebrow and deck sit outside the generated archive. A re-render
    # must not put the old section name back, and it refuses to run if they drift.
    if '<p class="eyebrow">Actualidad · +18</p>' not in archive_html:
        raise SystemExit("senales hub eyebrow must stay Actualidad · +18")
    if "Todo lo que publicamos sobre casinos cripto, de lo más nuevo a lo más viejo." not in archive_html:
        raise SystemExit("senales hub intro drifted")
    if "Declarado sale del texto del operador. No es un ranking." in archive_html.split("<!-- senales:archive -->", 1)[0]:
        raise SystemExit("senales hub intro still uses the old Declarado line")
    assert_hero_matches_newest(home_html, home_items[0])
    archive_html = replace_marked(
        archive_html, ARCHIVE_START, ARCHIVE_END, render_archive(ordered), "archive"
    )
    archive_html = replace_jsonld(archive_html, render_jsonld(ordered))
    fecha = collection_fecha(ordered)
    home_html, archive_html, sitemap_xml = replace_feed_dates(
        home_html, archive_html, SITEMAP_PATH.read_text(), fecha
    )
    return home_html, archive_html, sitemap_xml, home_items, ordered


def main() -> int:
    parser = argparse.ArgumentParser(description="Render homepage and /actualidad/ from content/senales.json")
    parser.add_argument("--check", action="store_true", help="fail if rendered HTML is stale")
    args = parser.parse_args()
    home_html, archive_html, sitemap_xml, home_items, ordered = build()
    if args.check:
        stale = []
        if home_html != HOME_PATH.read_text():
            stale.append(str(HOME_PATH))
        if archive_html != ARCHIVE_PATH.read_text():
            stale.append(str(ARCHIVE_PATH))
        if sitemap_xml != SITEMAP_PATH.read_text():
            stale.append(str(SITEMAP_PATH))
        if stale:
            print("stale señales HTML: " + ", ".join(stale), file=sys.stderr)
            print("run: python3 scripts/render_senales.py", file=sys.stderr)
            return 1
    else:
        HOME_PATH.write_text(home_html)
        ARCHIVE_PATH.write_text(archive_html)
        SITEMAP_PATH.write_text(sitemap_xml)
    expired = [item["id"] for item in ordered if item.get("_expired")]
    listed = itemlist_rows(ordered)
    print(f"homepage ({HOME_LIMIT}): " + ", ".join(item["id"] for item in home_items))
    print(f"archive ({len(ordered)}): " + ", ".join(item["id"] for item in ordered))
    print("expired (archive only): " + (", ".join(expired) if expired else "none"))
    print(f"itemlist ({len(listed)}): " + ", ".join(item["id"] for item in listed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

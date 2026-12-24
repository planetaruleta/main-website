#!/usr/bin/env python3
"""Render mesa fichas for the seven offshore operators.

Facts come from the homepage intel JSON, the señales archive, and the 03 OCT 2026
fact-check of official help, terms, and licence pages. HTML in /casinos/ is the
published page. Re-run this script after editing copy here.
Unverified cells stay explicit. No scores, no affiliate URL, no /casinos/ play pages.
"""

from __future__ import annotations

import html
import json
import re
import sys
from html.parser import HTMLParser
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_chrome  # noqa: E402
import render_senales  # noqa: E402  same expired rule and badge as /actualidad/
import casino_layout  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.planetaruleta.com"
ORG_ID = f"{HOST}/#organization"

OPS = [
    ("rainbet", "Rainbet", True, "En Casinos"),
    ("shuffle", "Shuffle", True, "En Casinos"),
    ("stake", "Stake", True, "En Casinos"),
    ("cloudbet", "Cloudbet", True, "En Casinos"),
    ("roobet", "Roobet", True, "En Casinos"),
    ("duelbits", "Duelbits", True, "En Casinos"),
    ("goated", "Goated", True, "En Casinos"),
]

ROWS = [
    (
        "Tipo de bono real",
        [
            "Welcome: x40 sobre depósito+bono, o camino sin ese rollover. Race, torneo y RakeBoosts no son el welcome. La ayuda muestra un solo camino.",
            "Rakeback 5% del house edge (Bronze), cash, casino. Level Up es señal aparte (aprox). Bono de primer depósito: las bases no están publicadas.",
            "Rakeback 3.5% del house edge (welcome), vía código. No es un match con WR fijo.",
            "Hasta 2.500 USD en 30 días y 10% de rakeback. Sin requisito de apuesta publicado para el paquete.",
            "Instant RB · +10% welcome 24h. Tal cual la celda (30 SEP 2026). Sin WR en la celda.",
            "Rakeback: las cifras de la ayuda no cuadran (5% por ventana / máximo recurrente 25%). Bono de bienvenida en giros: fuente de terceros, no de primera mano · 24 OCT 2026. Sin requisito de apuesta en la celda.",
            "Bono de primer depósito: 100% hasta $1.000 USD, mínimo $20, rollover x35 sobre depósito + bono. Rakeback desde Bronze 1: la tasa base no está declarada en la ayuda de Goated (leída el 23 dic 2026).",
        ],
    ),
    (
        "Criptos / redes",
        [
            "FAQ 25 SEP 2026: BTC, ETH, LTC, XRP, SOL, TRX, BNB, USDT, USDC. Retiro AstroPay: AR, CL, CO, EC, MX, UY (ayuda de retiro fiat, leída el 23 dic 2026). Redes: no verificado · 03 OCT 2026.",
            "Clase: crypto · fiat/cards · ARS (Mercado Pago, NaranjaX, transferencia; ayuda 14 OCT 2026). Lista y redes: no verificado · 03 OCT 2026. USDT solo en el ejemplo de rakeback.",
            "Clase: crypto · fiat · Chile: Subtel ordenó bloquear stake.com (01 SEP 2026). Lista y redes: no verificado · 03 OCT 2026. BTC solo en el ejemplo de rakeback.",
            "Depósitos en cripto. La ayuda lista métodos locales solo para comprar cripto vía Swapped, un tercero: SPEI MX, PSE CO, Khipu/Webpay CL; AR y PE no figuran en la tabla del artículo 103366 (ayuda de métodos de pago, leída el 23 dic 2026). Lista y redes: en la ayuda de Cloudbet (23 nov 2026).",
            "Clase: crypto · fiat+Swapped · AR: transferencia con DNI (ayuda 18 JUN 2025) · fiat: 1% por depósito (T&C 9.7). Lista y redes: no verificado · 03 OCT 2026.",
            "Clase: crypto · compra fiat vía tercero (PIX BR, tarjetas). Sin método fiat MX/AR; MXN/ARS/CLP solo como moneda de referencia. Retiros solo crypto. Redes: no verificado · 24 OCT 2026. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            "USDC en ETH/SOL/BSC, USDT en ETH/SOL/Tron/BSC, BTC, ETH, SOL, XRP con tag, TRX, LTC, BNB. Compra con tarjeta vía Onramper. Métodos de pago locales de LatAm: no declarado en la ayuda de Goated (leída el 23 dic 2026). Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
        ],
    ),
    (
        "KYC",
        [
            "La ayuda de KYC, leída el 23 dic 2026, dice que en cripto no pide KYC para jugar o retirar, y que puede pedir verificación extra si hay actividad sospechosa. Terms §8.3 y §20.1, leídos el 23 dic 2026: pueden pedir documento, domicilio o selfie antes de un retiro o en cualquier momento; si el ID no se completa en 72 h pueden restringir la cuenta; la verificación puede tardar hasta 7 días hábiles. Sumsub está nombrado en el AML (lectura anterior, no repetida el 23 dic 2026).",
            "ID de gobierno antes del primer retiro (Terms). Help: email → datos → ID → prueba de domicilio.",
            "Help 24 ago 2026: pasaporte, DNI ambos lados o licencia ambos lados. Cuándo lo exigen: no verificado · 25 SEP 2026.",
            "Nivel 2: documento con foto, prueba de domicilio y verificación de rostro. Terms §21.1.5, leídos el 23 dic 2026: verificación al llegar a 2.200 USD depositados en total o superarlos. Sumsub sigue nombrado en una lectura anterior de los términos.",
            "L2 ID (pasaporte, licencia o documento de gobierno). Más detalle del disparador: no verificado · 03 OCT 2026.",
            "Controles reforzados alrededor de 2.000 EUR acumulados; pueden pedirlos en cualquier momento. Ayuda, artículo 16335255 · 24 OCT 2026.",
            "Nivel 1 (nombre legal, fecha de nacimiento y dirección) obligatorio antes de depositar, retirar o usar vault. Nivel 2 (documento) y Nivel 3 (domicilio) solo si el equipo lo pide; los retiros se pausan hasta aprobar. Ayuda, 21 dic 2026.",
        ],
    ),
    (
        "Sportsbook",
        [
            "Sportsbook declarado en la homepage y en /sportsbook (título \"Online Sportsbook\"). 03 OCT 2026.",
            "Sportsbook declarado: título de la homepage y /sports. El help de coin-mixing nombra \"the sportsbook\". El rakeback no corre en sports. 03 OCT 2026.",
            "Sportsbook declarado en el help (sección Sports; las apuestas sports cuentan al wager). No pudimos leer stake.com/sports (03 OCT 2026).",
            "Sportsbook declarado: /en/sports, título \"Crypto Sports Betting\". 03 OCT 2026.",
            "Sportsbook listado en su home (31 OCT 2026).",
            "Sportsbook declarado en la ayuda (Fast Facts, 16780663). 24 OCT 2026.",
            "Sportsbook declarado: el sitio lista Sports y los términos remiten a Sportsbook Rules. 23 dic 2026.",
        ],
    ),
    (
        "Licencia",
        [
            "Registro de anjouangaming.com: Rain Group Ltd, ALSI-152406029-FI2, estado \"valid\", vencimiento 13 jun 2027; leído el 23 dic 2026. Observación del registro, no confirmación de validez jurídica.",
            "Curaçao Gaming Authority, OGL/2024/1337/0628, Natural Nine B.V. (160998). /info/license dice \"Gaming Control Board\"; Terms y el certificado CGA dicen \"Gaming Authority\". Certificado Active.",
            "Curaçao-class por certificado CGA: OGL/2024/1451/0918, Active, otorgado 09/06/2025. Pie del sitio: Medium Rare N.V., sin número de licencia (31 OCT 2026).",
            "Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Ayuda de licencias, leída el 23 dic 2026. Una licencia offshore no es una licencia local de tu país.",
            "Curaçao, OGL/2024/687/0427, Raw Entertainment B.V. (157205), según sus términos y el pie de su home (31 OCT 2026). Sin captura del registro del regulador. Una licencia offshore no es una licencia local de tu país.",
            "Curaçao Gaming Authority, OGL/2024/1507/0838, Liquid Entertainment N.V. (153298). Certificado CGA: activa, otorgada el 01/11/2024. Una licencia offshore no es una licencia local de tu país.",
            "Registro de anjouangaming.com: Mirai Kaze Ltd, ALSI-202411063-FI2, del 4 nov 2024 al 3 nov 2027; verificado el 23 dic 2026. Observación del registro, no confirmación de validez jurídica. Una licencia de Anjouan no es una licencia local de tu país.",
        ],
    ),
    (
        "En Casinos",
        [
            "sí",
            "sí",
            "sí",
            "sí",
            "sí",
            "sí",
            "sí",
        ],
    ),
    (
        "Última revisión",
        [
            "Bono de bienvenida y apuesta máxima 2% o 1%: 23 dic 2026. RakeBoosts: 05 OCT 2026. Daily Race 03 OCT y 26 SEP, torneo Gates 30 SEP 2026.",
            "28 SEP 2026 (rakeback). Level Up: 02 OCT 2026.",
            "25 SEP 2026",
            "Bono, giros, licencia, KYC, métodos de pago, países y retiros: 23 dic 2026. Criptos, depósito y apuesta mínimos: 23 NOV 2026. Sportsbook: 03 OCT 2026.",
            "30 SEP 2026 (bono, KYC, métodos). Sportsbook y licencia: verificados el 31 OCT 2026.",
            "24 OCT 2026 (licencia, métodos, países, retiros). Bono de bienvenida y licencia de Anjouan en .io: fuente de terceros. · Plazo y mínimos de retiro: ayuda 16780663 y 16798784, 30 OCT 2026. · Rollover del depósito (§5.3) y plazos indicativos (§7.3): términos, 25 NOV 2026.",
            "23 dic 2026 (términos, ayuda, registro de Anjouan).",
        ],
    ),
]


def e(text: str) -> str:
    return html.escape(text, quote=True)


# Dated warning. The sentence is a paraphrase, so it is not quoted.
# Same Ministério da Saúde URL as /juego-responsable/ (no params).
WARN_URL = "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental/nao-aposte-sua-saude"
WARN_TEXT = "Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país."


def peel_warn(text: str) -> tuple[str, bool]:
    token = " " + WARN_TEXT
    if token not in text:
        return text, False
    return text.replace(token, ""), True


def warn_html() -> str:
    return (
        f'<p><a href="{WARN_URL}" target="_blank" rel="noopener">{e(WARN_TEXT)}</a></p>'
    )


def compare_table(current: str | None = None) -> str:
    heads = []
    for slug, name, _has_ficha, sub in OPS:
        label = f'<a href="/casinos/{slug}/">{e(name)}</a>'
        heads.append(f'                <th scope="col">{label}<span>{e(sub)}</span></th>\n')
    body = []
    for label, cells in ROWS:
        tds = []
        for (_slug, name, _has_ficha, _sub), cell in zip(OPS, cells):
            cell_body, has_warn = peel_warn(cell)
            note = warn_html() if has_warn else ""
            cell_date = ""
            if name == "Cloudbet" and label == "Tipo de bono real":
                cell_date = '<span class="cell-date">23 dic 2026</span>'
            elif name == "Cloudbet" and label == "KYC":
                cell_date = '<span class="cell-date">23 dic 2026</span>'
            elif name == "Cloudbet" and label == "Criptos / redes":
                cell_date = '<span class="cell-date">23 dic 2026</span>'
            tds.append(
                f'                <td data-op="{e(name)}" data-label="{e(label)}"><span class="op-name">{e(name)}</span>{e(cell_body)}{note}{cell_date}</td>\n'
            )
        body.append(
            "              <tr>\n"
            f'                <th scope="row">{e(label)}</th>\n'
            + "".join(tds)
            + "              </tr>\n"
        )
    return f"""
        <p class="scroll-hint">Desliza para comparar</p>
        <div class="cmp-scroll">
          <table class="cmp">
            <caption>Misma tabla en Casinos y al pie de cada ficha. Sin insignia de ganador. Si no encontramos el dato, lo decimos.</caption>
            <thead>
              <tr>
                <th scope="col">Dato</th>
{''.join(heads)}
              </tr>
            </thead>
            <tbody>
              {''.join(body)}
            </tbody>
          </table>
        </div>
        {compare_cards(current)}
"""


def compare_cards(current: str | None = None) -> str:
    """One card per casino for narrow screens. Desktop keeps the table."""
    cards = []
    for index, (slug, name, _has_ficha, _sub) in enumerate(OPS):
        rows = []
        for label, cells in ROWS:
            if label not in {"Tipo de bono real", "Criptos / redes", "KYC", "Licencia"}:
                continue
            body, _has_warn = peel_warn(cells[index])
            rows.append(
                f'<div class="cmp-card-row"><dt>{e(label)}</dt><dd>{e(body)}</dd></div>'
            )
        cards.append(
            f'<article class="cmp-card{" is-current" if slug == current else ""}">'
            f'<h3><a href="/casinos/{e(slug)}/">{e(name)}</a></h3>'
            f'<dl>{"".join(rows)}</dl>'
            "</article>"
        )
    return '<div class="cmp-cards">' + "".join(cards) + "</div>"


def org() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "Planeta Ruleta",
        "url": f"{HOST}/",
        "logo": f"{HOST}/img/logo-claro.png",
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
    }


def crumbs_html(items: list[tuple[str, str | None]]) -> str:
    lis = []
    for name, href in items:
        if href:
            lis.append(f'<li><a href="{e(href)}">{e(name)}</a></li>')
        else:
            lis.append(f'<li><span aria-current="page">{e(name)}</span></li>')
    return f'<nav class="crumbs" aria-label="Migas"><ol>{"".join(lis)}</ol></nav>'


def breadcrumb_ld(url: str, items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "@id": f"{url}#breadcrumb",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i,
                "name": name,
                "item": item,
            }
            for i, (name, item) in enumerate(items, start=1)
        ],
    }


def faq_ld(url: str, faqs: list[tuple]) -> dict:
    # JSON-LD keeps the plain answer. An optional third item is HTML-only.
    return {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "url": url,
        "inLanguage": "es",
        "isPartOf": {"@id": f"{HOST}/#website"},
        "mainEntity": [
            {
                "@type": "Question",
                "name": item[0],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item[1],
                },
            }
            for item in faqs
        ],
    }


def faq_html(faqs: list[tuple]) -> str:
    blocks = []
    for item in faqs:
        q, a = item[0], item[1]
        shown, has_warn = peel_warn(a)
        extra = ""
        gate = ""
        if len(item) > 2 and item[2]:
            if isinstance(item[2], str):
                # HTML comment only. It is not part of the visible answer or the JSON-LD.
                gate = item[2]
            else:
                href, anchor = item[2]
                # The visible anchor and the JSON-LD answer use the same trailing words.
                plain = anchor + "."
                if shown.endswith(plain):
                    shown = shown[: -len(plain)].rstrip()
                extra = f' <a href="{e(href)}">{e(anchor)}</a>.'
        note = warn_html() if has_warn else ""
        prefix = f"{gate}\n        " if gate else ""
        blocks.append(
            f"""{prefix}<details class="faq">
          <summary><h3>{e(q)}</h3></summary>
          <div class="answer"><p>{e(shown)}{extra}</p>{note}</div>
        </details>"""
        )
    return f'<div class="faq-list">{"".join(blocks)}</div>'


def sheet_html(rows: list[tuple[str, str]]) -> str:
    parts = []
    for dt, dd in rows:
        parts.append(f"<div><dt>{e(dt)}</dt><dd>{e(dd)}</dd></div>")
    return f'<dl class="sheet">{"".join(parts)}</dl>'


def fuentes_html(links: list[tuple[str, str]], plain: str = "") -> str:
    bits = []
    for label, href in links:
        bits.append(
            f'<a href="{e(href)}" target="_blank" rel="noopener">{e(label)}</a>'
        )
    extra = f" · {e(plain)}" if plain else ""
    return f'<p class="fuentes">Fuentes · {" · ".join(bits)}{extra}</p>'


def senales_block(data: dict) -> str:
    items = data["senales"]
    if not items:
        return "<p>No hay actualidad de este operador en el archivo. No es un hub por operador.</p>"
    return (
        "<p>Salen del archivo de Actualidad. No es un hub por operador.</p>\n          "
        + senales_html(items)
    )


def senales_html(items: list[dict]) -> str:
    lis = []
    for item in items:
        lis.append(
            f"""<li>
            <time datetime="{e(item["date"])}">{e(item["when"])}</time>
            <a href="/actualidad/#{e(item["id"])}">{e(item["title"])}</a>
            <p>{e(item["line"])}</p>
          </li>"""
        )
    return f'<ul class="senal-list">{"".join(lis)}</ul>'


def affiliate_html() -> str:
    return """<aside class="aff" aria-label="Enlace de afiliado"><span class="k">Afiliado</span>Enlace de afiliado no activo.</aside>"""


# No-JS fallback stays the public channel. The tracked invite (TG label
# site-cta) lives in js/config.js SITE_CTA_TG_URL; canal-cta.js rewrites
# a[data-site-cta-tg]. Do not put that invite in this href.
SITE_CTA_TG_URL = "https://t.me/planetaruleta"


def canal_cta_html(location: str) -> str:
    return f"""<aside class="flag-card flag-tg" aria-labelledby="canal-cta-title">
        <p class="flag-big" id="canal-cta-title">Te avisamos si algo cambia</p>
        <p>Publicamos las alertas con fuente en nuestro canal de Telegram. Esta invitación no es un enlace de afiliado y no abre un depósito.</p>
        <a class="flag-pill" href="{SITE_CTA_TG_URL}" data-site-cta-tg target="_blank" rel="noopener" data-cta="telegram" data-cta-location="{e(location)}">Súmate al canal</a>
      </aside>"""


LOGO_CLARO = "/img/logo-claro.png"
LOGO_OSCURO = "/img/logo-oscuro.png"
OG_IMAGE = f"{HOST}/img/og-planeta-ruleta.png"


def brand_imgs(width: str, height: str) -> str:
    return (
        f'<img class="logo-claro" src="{LOGO_CLARO}" alt="" width="{width}" height="{height}" />'
        f'<img class="logo-oscuro" src="{LOGO_OSCURO}" alt="" width="{width}" height="{height}" />'
    )


TONE_INIT = """<script>
(function () {
  var t = null;
  try {
    var q = new URLSearchParams(location.search).get("tono");
    if (q === "claro" || q === "oscuro") t = q;
    else t = localStorage.getItem("pr-tono-v5");
  } catch (e) {}
  if (t !== "oscuro" && t !== "claro") t = "claro";
  document.documentElement.setAttribute("data-tone", t);
})();
</script>"""

MESES = (
    "",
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


def fecha_larga(iso: str) -> str:
    year, month, day = iso.split("-")
    return f"{int(day)} de {MESES[int(month)]} de {year}"


def mast(path: str, dateline: str) -> str:
    nav = render_chrome.load_nav()
    chrome = render_chrome.render_nav(path, nav)
    return f"""<a class="skip" href="#contenido">Saltar al contenido</a>
  <header class="mast pr-mast">
  <div class="pr-top wrap">
    <a class="brand" href="/">{brand_imgs("36", "24")}<span class="brand-name">Planeta Ruleta</span></a>
    {chrome}
    <div class="pr-right">
      <button class="tone" type="button" aria-label="Cambiar tono: oscuro o claro"><span class="lbl o" data-t="oscuro">Oscuro</span><span class="sw" aria-hidden="true"></span><span class="lbl o" data-t="claro">Claro</span></button>
      <a class="pr-join" href="https://t.me/planetaruleta" target="_blank" rel="noopener" data-cta="telegram" data-cta-location="nav">Súmate al canal</a>
    </div>
  </div>
  <div class="pr-masthead wrap casino-dateline">
    <div class="dateline">{dateline}<p class="motto">La letra chica de los casinos, sin rodeos.</p><span>Juega informado</span></div>
  </div>
</header>"""


def footer(path: str) -> str:
    nav = render_chrome.load_nav()
    chrome = render_chrome.render_footer(path, nav)
    return f"""{chrome}
  <script src="/js/folds.js"></script>
  <script>
    (() => {{
      const year = new Date().getFullYear();
      document.querySelectorAll("[data-year]").forEach((el) => {{ el.textContent = String(year); }});
    }})();
  </script>
<script src="/js/nav.js" defer></script>
<script src="/js/tone.js" defer></script>"""


def head(title: str, description: str, path: str, graph: list, og_type: str = "article") -> str:
    url = f"{HOST}{path}"
    payload = {"@context": "https://schema.org", "@graph": graph}
    ld = json.dumps(payload, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
{TONE_INIT}

  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}" />
  <link rel="canonical" href="{e(url)}" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:type" content="{e(og_type)}" />
  <meta property="og:url" content="{e(url)}" />
  <meta property="og:description" content="{e(description)}" />
  <meta property="og:image" content="{OG_IMAGE}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Planeta Ruleta" />
  <meta property="og:locale" content="es_LA" />
  <meta property="og:site_name" content="Planeta Ruleta" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(description)}" />
  <meta name="twitter:image" content="{OG_IMAGE}" />
  <script type="application/ld+json">
{ld}
  </script>
  <meta name="theme-color" content="#D5E9DE" />
  <link rel="preload" href="/assets/fonts/ibarra-real-nova-600-normal-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/assets/fonts/ibarra-real-nova-500-normal-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="/css/fonts.css" />
  <link rel="stylesheet" href="/css/brand.css" />
  <link rel="stylesheet" href="/css/mesa.css" />
  <script src="/js/config.js"></script>
  <script src="/js/canal-cta.js"></script>
  <script src="/js/analytics.min.js"></script>
<link rel="preload" href="/assets/fonts/Gambarino-Regular.woff2" as="font" type="font/woff2" crossorigin />
<link rel="preload" href="/assets/fonts/Switzer-Variable.woff2" as="font" type="font/woff2" crossorigin />
<link rel="stylesheet" href="/css/fonts-v5.css" />
<link rel="stylesheet" href="/css/v5.css" />
<link rel="stylesheet" href="/css/casinos.css" />
</head>"""


def page(title: str, description: str, path: str, graph: list, body: str, og_type: str = "article", with_toc: bool = False, dateline: str = "", bare: bool = False, body_class: str = "") -> str:
    wrap = "wrap with-toc" if with_toc else "wrap"
    inner = body if bare else f'<div class="{wrap}">\n      {body}\n    </div>'
    cls = f' class="{body_class}"' if body_class else ""
    return f"""{head(title, description, path, graph, og_type)}
<body{cls}>
  {mast(path, dateline)}
  <main id="contenido">
    {inner}
  </main>
  {footer(path)}
</body>
</html>
"""


def otros_html(current: str | None) -> str:
    bits = []
    for slug, name, _has_ficha, _sub in OPS:
        if slug == current:
            continue
        bits.append(
            f'<li><a href="/casinos/{slug}/">{e(name)}</a><span class="tag">Ficha de casino</span></li>'
        )
    return f'<ul class="otros">{"".join(bits)}</ul>'


INDEX_FAQS = [
    (
        "¿Estas fichas son un ranking?",
        "No. No hay puntaje ni puesto. La comparación repite hechos declarados en las fichas o en Actualidad. Si no encontramos el dato, lo decimos.",
    ),
    (
        "¿Qué fichas están en Casinos?",
        "Siete: Rainbet, Shuffle, Stake, Cloudbet, Roobet, Duelbits y Goated. No hay puntaje ni enlace de afiliado.",
    ),
    (
        "¿El enlace de afiliado está activo?",
        "No. En cada ficha el espacio está y dice enlace de afiliado no activo. No hay botón de juego ni código para cargar. Si algún día hay enlaces de afiliado, se indicarán con claridad y no cambiarán cómo verificamos los datos.",
    ),
    (
        "¿Una licencia offshore es una licencia local?",
        "No. Una licencia offshore no es una licencia local de tu país. Casinos no ordena filas por licencia local. +18.",
    ),
]


def fichas_item_list(url: str) -> dict:
    return {
        "@type": "ItemList",
        "@id": f"{url}#fichas",
        "name": "Fichas de casinos cripto",
        "inLanguage": "es",
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "numberOfItems": len(OPS),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i,
                "name": name,
                "url": f"{HOST}/casinos/{slug}/",
            }
            for i, (slug, name, _has_ficha, _sub) in enumerate(OPS, start=1)
        ],
    }


def render_index() -> str:
    path = "/casinos/"
    url = f"{HOST}{path}"
    title = "Casinos cripto: 7 fichas, sin ranking | Planeta Ruleta"
    description = (
        "Siete fichas de casinos cripto offshore: Rainbet, Shuffle, Stake, Cloudbet, Roobet, Duelbits y Goated. "
        "Licencia que declaran, KYC y bono. Comparación sin puntaje. +18."
    )
    graph = [
        org(),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": "es",
            "isPartOf": {"@type": "WebSite", "@id": f"{HOST}/#website", "name": "Planeta Ruleta", "url": f"{HOST}/"},
            "about": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "mainEntity": {"@id": f"{url}#fichas"},
            "dateModified": "2026-11-04",
        },
        fichas_item_list(url),
        breadcrumb_ld(url, [("Inicio", f"{HOST}/"), ("Casinos", url)]),
        faq_ld(url, INDEX_FAQS),
    ]
    body = f"""
      {crumbs_html([("Inicio", "/"), ("Casinos", None)])}
      <header class="hero hub-split">
          <div>
          <p class="eyebrow">Casinos</p>
          <h1>Casinos cripto: lo que declara cada ficha</h1>
          <p class="lede">Siete fichas: Rainbet, Shuffle, Stake, Cloudbet, Roobet, Duelbits y Goated. La comparación repite lo declarado. Sin puntaje.</p>
          <p class="lede lede-next">El enlace de afiliado no está activo. Una licencia offshore no es una licencia local de tu país. +18.</p>
          </div>
          <aside class="hub-side">
<p class="meta"><b>Siete operadores</b> · <b>Sin puntaje</b> · <b>Afiliado</b> no activo</p>
          <div class="seals">
            <div class="seal"><span class="ring" aria-hidden="true"></span><span><b>Sin puntaje</b>no hay puesto<br>no hay ganador</span></div>
            <div class="seal"><span class="ring" aria-hidden="true"></span><span><b>Afiliado</b>enlace no activo<br>sin puerta de depósito</span></div>
          </div>
          </aside>
        </header>
      <section class="know" aria-labelledby="operadores-title">
        <h2 id="operadores-title">Lo que importa de cada casino</h2>
        <div class="op-index">
          {index_ops_html()}
        </div>
        <p class="sub">Los siete nombres abren su ficha. Antes de retirar, <a href="/retiros/">retiros</a>. Para clones y bonos falsos, <a href="/seguridad/">seguridad</a>. Las cuentas están en <a href="/calculadoras/">calculadoras</a>.</p>
      </section>
      {affiliate_html()}
      <section class="cmp-sec" id="comparacion" aria-labelledby="comparacion-title">
        <h2 id="comparacion-title">Comparación declarada</h2>
        <p class="cmp-note">Las siete fichas. Hechos de las fichas y de Actualidad. Dato sin confirmar = no verificado, con fecha. La fecha de esta página es el 4 nov 2026. Cada dato trae la suya en Última revisión.</p>
        {compare_table()}
      </section>
      <section class="block" id="faq" aria-labelledby="faq-title">
        <h2 id="faq-title">Preguntas</h2>
        {faq_html(INDEX_FAQS)}
      </section>
      {canal_cta_html("mesa-canal")}
"""
    newest = newest_casinos_date()
    dateline = (
        f'<span>Actualizado el <time datetime="{newest}">{fecha_larga(newest)}</time></span>'
    )
    return page(title, description, path, graph, body, og_type="website", dateline=dateline)


def newest_casinos_date() -> str:
    """Newest reading date already published on the seven fichas."""
    dates = ["2026-12-23"]
    for data in FICHAS.values():
        for key in ("modified", "reviewed", "published"):
            value = data.get(key)
            if isinstance(value, str) and len(value) == 10:
                dates.append(value)
    return max(dates)


FICHAS = {
    "rainbet": {
        "name": "Rainbet",
        "rewrite": True,
        "h1": "Rainbet: bono de bienvenida, retiros y KYC",
        "h1_visible": "Rainbet: bono de bienvenida, retiros y KYC",
        "title": "Rainbet: bono de bienvenida, retiros, países y KYC | Planeta Ruleta",
        "description": "Rainbet: bono de bienvenida 40x o sin ese rollover, apuesta máxima 2% o 1% según la página, retiros, países y KYC. Sin puntaje. +18.",
        "modified": "2026-11-04",
        "dateline": '<span>Bono, retiros y KYC revisados el 23 dic 2026 · ficha del <time datetime="2026-11-04">4 nov 2026</time></span>',
        "lede": [
            "Rainbet publica dos caminos de bienvenida: uno con 40x sobre depósito más bono y otro sin ese rollover. Sus páginas no coinciden en la apuesta máxima (2% o 1%) ni en si hay uno o dos caminos; revisa lo que muestra tu cuenta antes de depositar. +18.",
        ],
        "open_html": """<p>Una licencia offshore no es una licencia local de tu país.</p>
            <p>Revisar la ley local es responsabilidad tuya. +18.</p>""",
        "offshore": "Rainbet publica una licencia de Anjouan. Una licencia offshore no es una licencia local de tu país. Esta ficha no pone puntaje y no abre un depósito. +18.",
        "nav": [
            ("bono", "El bono de bienvenida de Rainbet y la contradicción del 2% y el 1%", "Bono"),
            ("retiros", "Retiros en Rainbet", "Retiros"),
            ("paises", "Países", "Países"),
            ("kyc", "KYC", "KYC"),
            ("licencia", "Licencia", "Licencia"),
            ("faq", "Preguntas", "Preguntas"),
            ("fuentes", "Fuentes y fechas", "Fuentes"),
            ("comparacion-title", "Comparación declarada", "Comparación"),
            ("otros", "Otros casinos", "Otros"),
        ],
        "sections_html": """<section class="block" aria-labelledby="bono">
          <h2 id="bono">El bono de bienvenida de Rainbet y la contradicción del 2% y el 1%</h2>
          <div class="prose">
            <p>Según la página de inicio, los términos de promociones y la ayuda de Rainbet (leídos el 23 dic 2026):</p>
            <ul>
              <li>Hay dos caminos en la página de inicio y en los términos de promociones. La ayuda First Deposit Promotion dice que hay uno solo, el 40x. No resolvemos cuál aplica a tu cuenta.</li>
              <li>Camino 40x Wager Locked: primer depósito 100% más 20 giros, segundo 50% más 20, tercero 100% más 20.</li>
              <li>Mínimo 30 USD y máximo 700 USD por tramo. 40x sobre depósito más bono. Giros en Sweet Bonanza.</li>
              <li>Slots con RTP mayor a 97,4% fuera. Los términos de promociones también dejan fuera Hacksaw y Nolimit.</li>
              <li>Camino No Wager Lock: hasta 100% que se reclama al jugar. El desbloqueo es la apuesta por 1% por 20%. Mínimo 30 USD y máximo 700 USD. Lo desbloqueado se puede retirar, sin ese 40x.</li>
              <li>Apuesta máxima con el bono activo: 2% del depósito según la página de inicio y los términos de promociones; 1% del depósito por apuesta según la ayuda Deposit Bonus Terms and Conditions, salvo que se indique otra cosa. Esa contradicción sigue publicada.</li>
            </ul>
            <aside class="band"><p class="k">Lo que no coincide</p><p>Apuesta máxima con el bono activo: 2% del depósito según la página de inicio y los términos de promociones; 1% según la ayuda. Revisa lo que muestra tu cuenta.</p></aside>
            <p>Hay que optar en la página de promociones. Los giros solo valen desde un país que admita Pragmatic Play, según esos términos. Eso es lo que publica el operador, no una licencia local.</p>
          </div>
        </section>
        <section class="block" id="plata" aria-labelledby="retiros">
          <h2 id="retiros">Retiros en Rainbet</h2>
          <span id="como-retirar"></span>
          <div class="prose">
            <p>Según los términos de Rainbet y su ayuda de retiros (leídos el 23 dic 2026):</p>
            <ul>
              <li>Retiro mínimo: 15 USD o el equivalente (§8.1).</li>
              <li>Sin comisión de retiro si el depósito se apostó al menos una vez; el doble si tomaste una promoción (§8.2).</li>
              <li>Depósitos en cripto sujetos a apostar 1x (§8.7). La ayuda Wager requirement for deposits pide apostar el depósito 1x antes de retirar o hacer tip.</li>
              <li>Retiro en cripto: Rainbet lista monedas y redes. El equipo suele revisar y procesar en 5 a 15 minutos. No cobra comisión de transacción, solo la de la red. "Suele" no es un plazo garantizado.</li>
              <li>Retiro fiat con AstroPay: en Latinoamérica la lista incluye Argentina, Chile, Colombia, Ecuador, México y Uruguay. Perú no figura. Mínimo 50, sin moneda aclarada. Comisión 0,5%. Hace falta una cuenta activa de AstroPay. Pagar o cobrar por un método local no es una licencia local.</li>
            </ul>
            <p>Guías: <a href="/retiros/">retiros</a>, <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda un retiro cripto</a> y <a href="/guias/retiro-pendiente-en-revision/">retiro pendiente o en revisión</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="paises">
          <h2 id="paises">Países</h2>
          <div class="prose">
            <p>Los términos de Rainbet, §4.1.3, leídos el 23 dic 2026, restringen a residentes o acceso desde Estados Unidos y sus territorios, Francia y sus territorios, Países Bajos y sus territorios (incluye Bonaire, Sint Eustatius, Saba, Aruba, Curaçao y Sint Maarten), Australia y sus territorios, Austria, Alemania, Reino Unido y España. Ningún país de Latinoamérica está nombrado en esa lista. Los mismos términos dejan en ti asegurarte de que el juego sea lícito donde estás. Eso es lo que publica el operador, no una licencia local y no dice que el juego online sea legal donde vives.</p>
            <p>Una licencia offshore no es una licencia local de tu país. País por país, primero la ley: <a href="/guias/rainbet-por-pais/">Rainbet en Colombia</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="kyc">
          <h2 id="kyc">KYC</h2>
          <div class="prose">
            <p>La ayuda de KYC de Rainbet, leída el 23 dic 2026, dice que en transacciones cripto no pide KYC para jugar o retirar; Interac pide nivel 2; y puede pedir verificación adicional si hay actividad sospechosa. Los términos, §8.3 y §20.1, leídos el 23 dic 2026, permiten pedir documento con foto, domicilio o selfie antes de un retiro o en cualquier momento. Si la verificación no se completa en 72 horas, pueden restringir la cuenta. El análisis puede tardar hasta 7 días hábiles. Las dos páginas siguen publicadas; no las conciliamos.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="licencia">
          <h2 id="licencia">Licencia</h2>
          <div class="prose">
            <p>Rainbet publica una licencia de Anjouan. Una licencia offshore no es una licencia local de tu país. Esta ficha no pone puntaje y no abre un depósito. +18.</p>
            <p>Licencia, dueño y qué pudimos verificar: <a href="/guias/rainbet-que-se-puede-verificar/">¿Rainbet es confiable? Licencia, dueño y qué pudimos verificar</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="fuentes">
          <h2 id="fuentes">Fuentes y fechas</h2>
          <div class="prose">
            <ul>
              <li><a href="https://rainbet.com/" target="_blank" rel="noopener">Página de inicio de Rainbet</a>, leída el 23 dic 2026.</li>
              <li><a href="https://rainbet.com/deposit-promotion-terms" target="_blank" rel="noopener">Términos de promociones</a>, leídos el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/15268657-first-deposit-promotion" target="_blank" rel="noopener">Ayuda: First Deposit Promotion</a>, leída el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/9831951-deposit-bonus-terms-and-conditions" target="_blank" rel="noopener">Ayuda: Deposit Bonus Terms and Conditions</a>, leída el 23 dic 2026.</li>
              <li><a href="https://rainbet.com/terms" target="_blank" rel="noopener">Términos de servicio</a>, leídos el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/15254950-how-to-make-a-fiat-withdraw" target="_blank" rel="noopener">Ayuda: retiro fiat</a>, leída el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/15254412-how-to-make-a-crypto-withdraw" target="_blank" rel="noopener">Ayuda: retiro cripto</a>, leída el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/15264824-kyc" target="_blank" rel="noopener">Ayuda: KYC</a>, leída el 23 dic 2026.</li>
              <li><a href="https://help.rainbet.com/en/articles/16312455-wager-requirement-for-deposits" target="_blank" rel="noopener">Ayuda: requisito de apuesta del depósito</a>, leída el 23 dic 2026.</li>
            </ul>
          </div>
        </section>""",
        "faqs": [
            (
                "¿Rainbet tiene un solo camino de bienvenida o dos?",
                "La página de inicio y los términos de promociones, leídos el 23 dic 2026, muestran dos caminos: 40x sobre depósito más bono, y otro sin ese rollover. La ayuda First Deposit Promotion, leída el mismo día, dice que hay uno solo, el 40x. No resolvemos cuál aplica a tu cuenta.",
            ),
            (
                "¿La apuesta máxima con el bono es 2% o 1%?",
                "Los términos de promociones y la página de inicio, leídos el 23 dic 2026, dicen 2% del depósito. La ayuda Deposit Bonus Terms and Conditions, leída el mismo día, dice 1%. La contradicción sigue publicada. Revisa lo que muestra tu cuenta antes de depositar.",
            ),
            (
                "¿Cuál es el mínimo de retiro en Rainbet?",
                "Según los términos, §8.1, leídos el 23 dic 2026, el mínimo es 15 USD o el equivalente. Con AstroPay, la ayuda de retiro fiat, leída el mismo día, dice mínimo 50, sin aclarar la moneda, y una comisión de 0,5%.",
            ),
            (
                "¿Rainbet pide KYC para retirar?",
                "La ayuda de KYC, leída el 23 dic 2026, dice que en cripto no pide KYC para jugar o retirar. Los términos, §8.3 y §20.1, leídos el mismo día, permiten pedir documento, domicilio o selfie antes de un retiro o en cualquier momento. Las dos páginas siguen publicadas.",
            ),
            (
                "¿Hay enlace de afiliado o código para cargar?",
                "No. El espacio está en la ficha y dice enlace de afiliado no activo. Esta página no abre una puerta de depósito. Si algún día hay enlaces de afiliado, se indicarán con claridad y no cambiarán cómo verificamos los datos.",
            ),
        ],
    },
    "shuffle": {
        "name": "Shuffle",
        "h1": "Shuffle: ficha de casino",
        "title": "Shuffle: licencia, KYC y rakeback (ficha) | Planeta Ruleta",
        "description": "Rakeback 5% del house edge (Bronze) y licencia Curaçao OGL/2024/1337/0628. Sin puntaje. Una licencia offshore no es una licencia local de tu país. +18.",
        "modified": "2026-11-04",
        "lede": [
            "Shuffle está en Casinos como operador crypto/offshore, con licencia de Curaçao publicada a nombre de Natural Nine B.V.",
            "El dato de bono que la fila defiende es rakeback de casino. El Level Up es otra señal, con números aproximados. Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Natural Nine B.V. (160998), Korporaalweg 10, Willemstad. Declarado en /info/license, Terms y homepage."),
            ("Licencia", "Curaçao Gaming Authority, OGL/2024/1337/0628, Natural Nine B.V. (160998). /info/license dice \"Gaming Control Board\"; Terms y el certificado CGA dicen \"Gaming Authority\". Certificado Active. Una licencia offshore no es una licencia local de tu país."),
            ("Monedas", "La celda de métodos es la clase: crypto · fiat/cards. No hay catálogo de monedas ni de redes en la ficha. USDT aparece en el ejemplo de rakeback (1000 USDT), no como lista. Catálogo: no verificado · 03 OCT 2026."),
            ("Idiomas", "no verificado · 03 OCT 2026. Esta ficha está en español de Latinoamérica; eso no dice qué idiomas publica el operador."),
            ("Última revisión", "Rakeback verificado el 28 SEP 2026. Level Up: 02 OCT 2026. KYC: 25 SEP 2026. MXN por SPEI: 22 OCT 2026. Huecos marcados al armar la ficha: 03 OCT 2026."),
        ],
        "fuentes": [
            ("shuffle.com", "https://shuffle.com/"),
            ("Licencia", "https://shuffle.com/info/license"),
            ("Terms", "https://shuffle.com/info/terms"),
            ("Account verification", "https://help.shuffle.com/en/articles/6918878-account-verification"),
            ("Coin-mixing", "https://help.shuffle.com/en/articles/6941286-coin-mixing"),
            ("Rakeback", "https://help.shuffle.com/en/articles/10020509-how-does-rakeback-work"),
            ("Cómo se gana el rakeback", "https://help.shuffle.com/en/articles/10020510-how-do-i-earn-rakeback"),
            ("Level Up", "https://help.shuffle.com/en/articles/8528228-shuffle-level-up-bonus"),
            ("Promo Level Up", "https://shuffle.com/promotions/level-up"),
            ("SPEI / MXN", "https://help.shuffle.com/en/articles/17684669-how-to-deposit-and-withdraw-with-spei"),
            (
                "Certificado CGA",
                "https://cert.cga.cw/certificate?id=ZXlKcGRpSTZJazlqWkhKRk1ETnNlVWh1TUVGNlRVZGFjMUpLZDFFOVBTSXNJblpoYkhWbElqb2llbWQ1Y0ROUlRXeE5ZbFp1UzJWM1ZUTlJOelp2VVQwOUlpd2liV0ZqSWpvaVlqWm1NelJrWkRjeE9UWmtOakEwTURJMU9XRXlNVEJtWkdJMU1tTmtZalppWlRNeFpqSmxOMkZqTWpsbU5HSTJOVEprWXpVNVpXRXhPVE5oWWprMk55SXNJblJoWnlJNklpSjk%3D",
            ),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "La homepage declara depósitos fiat con tarjeta, Apple Pay y Google Pay, vía socios de pago, más la clase crypto. Los Terms hablan de retiros fiat. La celda de la ficha no lista monedas.",
            "Pesos (ARS): según el artículo de ayuda de Shuffle sobre Mercado Pago, NaranjaX y transferencia (actualizado el 14 OCT 2026, verificado el 15 OCT 2026), depositas en ARS por transferencia inmediata, Mercado Pago o NaranjaX al CBU/CVU o alias que te muestran en cada depósito, y retiras solo por transferencia a un CBU o CVU de 22 dígitos (sin alias) a tu nombre, con el mismo CUIT/CUIL de tu cuenta. Mínimo 7.500 ARS y máximo 7.500.000 ARS por operación, en los dos sentidos. Según ese artículo, Shuffle no cobra comisión por depositar ni retirar en ARS. Antes de cobrar te piden un documento con foto. Casi instantáneo es lo que dice la ayuda, no un plazo. Que acepte pesos no cambia la licencia: sigue siendo Curaçao. Una licencia offshore no es una licencia local de tu país. Otros países: en la ayuda de Shuffle no encontramos artículos de moneda local para Chile, Colombia o Perú (búsqueda del 15 OCT 2026); Brasil tiene uno propio (BRL con PIX). Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país. Pagar en moneda local no es una licencia local. Fuente: ayuda de Shuffle.",
            "Pesos mexicanos (MXN), ayuda de Shuffle sobre pesos mexicanos (MXN), artículo 17684669, captura 22 OCT 2026. Depósitos por SPEI y retiros por transferencia bancaria (CLABE): mínimo 90 MXN y máximo 20 mil MXN por transacción, sin comisión de Shuffle, disponible 24/7. Para retirar hace falta la verificación de nivel 2, con identificación con foto válida, y la CLABE a nombre del titular de la cuenta. El depósito también tiene que salir de una cuenta a ese mismo nombre. Según Shuffle, el retiro aprobado llega en pocos minutos; no lo comprobamos. La búsqueda del 15 OCT 2026 no encontró este artículo. Que acepte MXN no cambia la licencia: sigue siendo Curaçao, no una licencia de México. No reemplaza el chip de rakeback.",
            "USDT está en el ejemplo de rakeback del help (1000 USDT a 2% de house edge → 1 USDT). Eso no es un catálogo de redes.",
            "Antes de retirar hay que apostar 1x el depósito (help de coin-mixing, 28 jul 2026). No hay horas de pago: el retiro de la ficha sigue en sin dato. Que el pago en pesos pase por CBU/CVU no lo convierte en un casino regulado en Argentina.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><div class="prose"><p>Guías con la lectura del 16 dic 2026: <a href="/retiros/">retiros</a>, <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda</a> y <a href="/guias/txid-y-red-equivocada/">TXID y red equivocada</a>, <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a> y <a href="/guias/retiro-en-revision-y-rechazo/">por qué rechazan o demoran</a>.</p></div>',
        "bono": [
            "Chip de la fila: rakeback de casino = 5% del house edge, en cash, no en sports, y no es un match de depósito. Ejemplo declarado: apostar 1000 USDT en un juego con 2% de house edge devuelve 1 USDT, se gane o se pierda. Se desbloquea al apostar 1.000 USD en total (Bronze) y se reclama en la página VIP. Help del 21 oct 2024, verificado el 28 SEP 2026.",
            "Las bases de un bono de primer depósito con rollover no están publicadas. No inventamos un Nx.",
            "Level Up (02 OCT 2026) es otra señal: al subir de rango se abren Rank Up, Level Up Reload y Recent Play. Los montos del escalón 1 están publicados como aproximados (Silver ≈ 25 USD, Gold ≈ 210 USD, y el resto en la señal). No reemplaza el chip. La promo figura desde el 1 nov 2024 hasta el 2 nov 2026.",
            ],
        "kyc": "KYC declarado: los Terms pueden exigir pasaporte, DNI o licencia al cruzar un umbral y, en cualquier caso, antes del primer retiro. El help de Account Verification describe niveles: email, datos básicos, ID de gobierno y prueba de domicilio. Fuente: Terms y help, señal del 25 SEP 2026.",
        "offshore": "Shuffle publica OGL/2024/1337/0628 a nombre de Natural Nine B.V. /info/license dice Curaçao Gaming Control Board; Terms y el certificado CGA dicen Curaçao Gaming Authority. Una licencia offshore no es una licencia local de tu país. Esta ficha no rankea operadores y no explica cómo evadir un bloqueo. +18.",
        "senales": [
            {
                "id": "metodos-shuffle-spei-mxn-2026-10-22",
                "date": "2026-10-22",
                "when": "22 OCT 2026 · Métodos",
                "title": "MXN: depósito SPEI, retiro por transferencia (CLABE), 90 a 20 mil",
                "line": "Texto de Shuffle (ayuda), artículo 17684669, captura 22 OCT 2026. Sin comisión de Shuffle. Shuffle dice que llega en pocos minutos: no lo comprobamos. No es el chip de rakeback.",
            },
            {
                "id": "bono-shuffle-level-up-approx-2026-10-02",
                "date": "2026-10-02",
                "when": "02 OCT 2026 · Bono",
                "title": "Level Up ≠ solo rakeback: paquete aprox",
                "line": "Help y promo oficiales. Números aproximados en el escalón 1. No es el rakeback 5% HE. Verificado el 02 OCT 2026.",
            },
            {
                "id": "bono-shuffle-rakeback-5pct-he-2026-09-25",
                "date": "2026-09-28",
                "when": "28 SEP 2026 · Bono",
                "title": "Rakeback ≠ match: 5% del house edge (Bronze)",
                "line": "Este es el chip de la fila. Cash, casino, no sports. Bono de primer depósito sin bases publicadas.",
            },
            {
                "id": "kyc-shuffle-id-before-wd-2026-09-25",
                "date": "2026-09-25",
                "when": "25 SEP 2026 · KYC",
                "title": "Documento de identidad antes del primer retiro",
                "line": "Terms y help de verificación. Además, 1x del depósito antes de retirar. Sin SLA de horas.",
            },
        ],
        "faqs": [
            (
                "¿El rakeback de Shuffle es un bono de bienvenida con rollover?",
                "No. El help, verificado el 28 SEP 2026, dice 5% del house edge en cash, en juegos de casino, no en sports, y no es un depósito match. Las bases de un bono de primer depósito con rollover no están publicadas.",
            ),
            (
                "¿Level Up reemplaza al chip de la ficha?",
                "No. El Level Up del 02 OCT 2026 es una señal aparte: Rank Up, Level Up Reload y Recent Play, con montos aproximados. El chip de la fila sigue siendo rakeback 5% HE (Bronze).",
            ),
            (
                "¿Cuándo piden documento?",
                "Los Terms dicen que pueden exigir pasaporte, DNI o licencia al cruzar un umbral y, en cualquier caso, antes del primer retiro. El help describe niveles: email, datos básicos, ID de gobierno y prueba de domicilio. Señal del 25 SEP 2026.",
            ),
            (
                "¿Qué licencia publica Shuffle?",
                "El número es OGL/2024/1337/0628, Natural Nine B.V. /info/license dice Curaçao Gaming Control Board; Terms y el certificado CGA dicen Curaçao Gaming Authority. Una licencia offshore no es una licencia local de tu país. El enlace de afiliado de esta ficha no está activo. +18.",
            ),
        ],
    },
    "stake": {
        "name": "Stake",
        "h1": "Stake: ficha de casino",
        "title": "Stake: licencia, KYC y rakeback (ficha) | Planeta Ruleta",
        "description": "Según sus Terms (§14.3, verificados el 30 oct 2026), Stake.com no se puede usar desde Argentina, Colombia, México ni Perú. Licencia de Curazao. +18.",
        "modified": "2026-11-04",
        "lede": [
            "Stake está en Casinos como operador crypto/offshore. Los Terms de Stake.com (§14.3, verificados el 30 oct 2026) listan a Argentina, Colombia, México y Perú, junto con otros países, como \"Prohibited Jurisdictions\": desde ahí no se puede usar Stake.com.",
            "La licencia que citamos sale de un certificado de la Curaçao Gaming Authority (CGA): el número de licencia no aparece en los Terms de Stake.com (verificados el 30 oct 2026) ni en el texto del pie del sitio (verificado el 31 oct 2026). Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Medium Rare N.V. (145353), en el certificado CGA de stake.com. Los Terms de Stake.com (§2.1, verificados el 30 oct 2026) también dicen que, al registrarte, el contrato es con Medium Rare N.V.; el número de licencia no aparece en ese texto."),
            ("Licencia", "Curaçao-class. Certificado CGA OGL/2024/1451/0918, otorgado el 09/06/2025, estado Active. Es certificado del regulador, no una frase leída en el footer de stake.com. Una licencia offshore no es una licencia local de tu país."),
            ("Monedas", "La celda de métodos es la clase: crypto · fiat. No hay catálogo de monedas ni de redes. BTC aparece en el ejemplo de rakeback, no como lista. Catálogo: no verificado · 03 OCT 2026."),
            ("Idiomas", "no verificado · 03 OCT 2026. Esta ficha está en español de Latinoamérica; eso no dice qué idiomas publica el operador."),
            ("Última revisión", "Ficha y señal de welcome: 25 SEP 2026 (help fechado 24 ago 2026). Huecos marcados al armar la ficha: 03 OCT 2026."),
        ],
        "licencia_note_html": '<p>Stake.com no es el sitio de PBA, ni stake.mx, ni stake.com.co, ni stake.pe: ver <a href="/guias/stake-por-pais/">Stake por país</a>.</p>',
        "fuentes": [
            ("stake.com", "https://stake.com/"),
            ("Welcome offer", "https://help.stake.com/en/articles/5091363-how-to-get-my-welcome-offer"),
            ("Proof of identity", "https://help.stake.com/en/articles/5886574-proof-of-identity-acceptable-documentation"),
            ("Retiro crypto", "https://help.stake.com/en/articles/5091165-crypto-how-to-make-a-withdrawal"),
            ("Ayuda de retiros crypto", "https://help.stake.com/en/articles/4915741-crypto-help-with-withdrawals"),
            ("Wager crypto", "https://help.stake.com/en/articles/4929043-what-is-a-wager-requirement-for-crypto"),
            ("Wager en moneda local", "https://help.stake.com/en/articles/8226254-is-there-a-wager-requirement-for-local-currencies"),
            ("Deposit bonus", "https://help.stake.com/en/articles/9609744-what-is-a-deposit-bonus-requirement"),
            ("Subtel: bloqueo de 42 sitios (1 sep 2026)", "https://www.subtel.gob.cl/subtel-ordena-bloqueo-de-42-sitios-de-apuestas-online/"),
            (
                "Certificado CGA",
                "https://cert.cga.cw/certificate?id=ZXlKcGRpSTZJbkJtT0dKb04zWTRhbmc1VERsd1RXTTRRMjVHZDNjOVBTSXNJblpoYkhWbElqb2lSVEJwU2t0emJYSm9LMUkzYm04NVVqSkZRMnRxZHowOUlpd2liV0ZqSWpvaVpEWm1NV0kwT1dNeE9XVmpaVFkyTnpFd01HVmpPV1V4WmpWaU5qRm1NVEprWXpjd05tTTJaamczWkdNM1pHSXdaVEl6T1RFeVlUSXlOell6TnpJNVpTSXNJblJoWnlJNklpSjk%3D",
            ),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "El help declara retiros crypto y reglas de apuesta para moneda local / FIAT. La celda de la ficha es crypto · fiat, sin lista de monedas.",
            "Moneda local, país por país (ayuda de Stake.com: artículos de depósito y de retiro con tarjeta, del 24 y el 22 AGO 2026, verificados el 15 OCT 2026). Chile: el 1 sep 2026, Subtel ordenó bloquear stake.com en Chile junto con otros 41 sitios (comunicado de Subtel, verificado el 4 nov 2026). México, Colombia, Perú y Argentina: no encontramos un método de pago en moneda local en la ayuda (búsqueda del 15 OCT 2026), y los cuatro están entre las \"Prohibited Jurisdictions\" de los Terms de Stake.com (§14.3, verificados el 30 oct 2026). La tabla de la ayuda de tarjetas lista monedas de la región: Costa Rica, Guatemala, Honduras, Jamaica, Nicaragua, Trinidad y Tobago, y dólares en Ecuador, Panamá, Paraguay, República Dominicana, El Salvador y Uruguay. Pagar en moneda local no es una licencia local. Fuente: ayuda y Terms de Stake.com.",
            "BTC está en el ejemplo de rakeback (1 BTC apostado a 2% de house edge → 0,0007 BTC). Eso no es un catálogo de redes.",
            "Antes de retirar hay que apostar el 100% del depósito, en crypto y en moneda local (help del 24 ago 2026). En crypto no hay plazo en horas: montos grandes pueden ir a proceso manual y la red tiene sus confirmaciones. En moneda local, la ayuda habla de hasta 3 días hábiles para banco o tarjeta. El retiro de la ficha sigue en sin dato. Pagar en moneda local no es una licencia local.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><div class="prose"><p>Guías con la lectura del 16 dic 2026: <a href="/retiros/">retiros</a>, <a href="/guias/minimo-de-retiro-cripto/">mínimo de retiro</a> y <a href="/guias/txid-y-red-equivocada/">TXID y red equivocada</a>, <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a> y <a href="/guias/retiro-en-revision-y-rechazo/">por qué rechazan o demoran</a>.</p></div>',
        "bono": [
            "Chip de la fila: el welcome desbloquea rakeback Bronze, 3.5% del house edge, con un código. No es un match de depósito con rollover fijo. Ejemplo declarado: 1 BTC apostado a 2% de house edge → 0,0007 BTC de rakeback. Help actualizado el 24 ago 2026.",
            "Según la ayuda, el rollover de un deposit-bonus varía. El help da un ejemplo de 30x y no fija un producto de match. No lo copiamos como chip.",
            "No hay señal de race ni de level-up de Stake en la ficha.",
        ],
        "kyc": "El help Proof of Identity (24 ago 2026) acepta pasaporte, documento nacional de ambos lados o licencia de ambos lados, fotografiado y con vigencia de al menos 3 meses. En qué momento lo exigen no quedó en ese fetch: no verificado · 25 SEP 2026. Fuente: help.stake.com.",
        "offshore": "La celda dice Curaçao-class porque el certificado CGA de stake.com está Active (certificado verificado el 31 oct 2026). El pie del sitio nombra a Medium Rare N.V. como dueña y operadora, pero no muestra un número de licencia (verificado el 31 oct 2026). Una licencia offshore no es una licencia local de tu país. Esta ficha no pone nota y no explica cómo evadir un bloqueo. +18.",
        "senales": [
            {
                "id": "bono-stake-rakeback-welcome-2026-09-25",
                "date": "2026-09-25",
                "when": "25 SEP 2026 · Bono",
                "title": "Welcome ≠ match: rakeback 3.5% del house edge vía código",
                "line": "Help oficial, actualizado 24 ago 2026. Este es el chip de la fila. El ejemplo 30x de un deposit-bonus no es la oferta de bienvenida publicada.",
            },
        ],
        "faqs": [
            (
                "¿El welcome de Stake es un match de depósito?",
                "No, en lo publicado en el help (24 ago 2026; ficha 25 SEP 2026). El welcome desbloquea rakeback Bronze: 3.5% del house edge, con un código. El rollover de un deposit-bonus varía; el help da un ejemplo 30x y no fija un match.",
            ),
            (
                "¿De dónde sale la licencia si el pie del sitio no la muestra?",
                "Del certificado CGA de stake.com: Medium Rare N.V. (145353), OGL/2024/1451/0918, otorgado el 09/06/2025, estado Active. El pie del sitio nombra a Medium Rare N.V. y su número de registro 145353, pero no un número de licencia (verificado el 31 oct 2026). Por eso la celda dice Curaçao-class.",
            ),
            (
                "¿Cuándo piden el documento?",
                "El help de Proof of Identity lista pasaporte, documento nacional de ambos lados o licencia de ambos lados, con foto y vigencia de al menos 3 meses (24 ago 2026). En qué momento lo exigen: no verificado · 25 SEP 2026.",
            ),
            (
                "¿Hay plazo de retiro o enlace de afiliado?",
                "En crypto, la ayuda no da horas de pago: los montos grandes pueden ir a proceso manual. En moneda local, según la ayuda, el retiro a banco o a tarjeta puede tardar hasta 3 días hábiles; en tarjeta, contados desde que Stake lo procesa (artículos 8222426 y 13903305, verificado el 30 oct 2026). El retiro de la ficha sigue en sin dato. Antes de retirar hay que apostar el 100% del depósito (help de crypto y de moneda local, 24 ago 2026). El enlace de afiliado de esta ficha no está activo.",
            ),
        ],
    },
    "cloudbet": {
        "name": "Cloudbet",
        "rewrite": True,
        "h1": "Bono Cloudbet: qué incluye y qué no",
        "h1_visible": "Bono Cloudbet: qué incluye y qué no",
        "title": "Bono Cloudbet 2026: paquete hasta 2.500 USD, giros gratis y bono sin depósito",
        "description": "Bono Cloudbet: paquete de hasta 2.500 USD en 30 días, con 10% de rakeback y cash drops. Giros gratis, bono sin depósito, KYC y retiro, según sus términos. +18.",
        "modified": "2026-11-23",
        "dateline": '<span>Bono, giros y retiros revisados el 23 dic 2026 · ficha del <time datetime="2026-11-23">23 nov 2026</time></span>',
        "lede": [
            "El paquete de bienvenida de Cloudbet llega hasta 2.500 USD en 30 días, con 10% de rakeback en casino y cash drops, y no incluye giros gratis. No es un bono de depósito con match; lo del calendario hay que reclamarlo en 24 horas o se pierde. +18.",
        ],
        "open_html": """<p>Una licencia offshore no es una licencia local de tu país.</p>
            <p>Revisar la ley local es responsabilidad tuya. +18.</p>""",
        "offshore": "Cloudbet publica Curaçao Gaming Authority, OGL/2024/328/0599, a nombre de Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. Esta ficha no pone puntaje y no abre un depósito. +18.",
        "nav": [
            ("giros", "¿Cloudbet da giros gratis?", "Giros"),
            ("sin-deposito", "¿Cloudbet tiene bono sin depósito?", "Sin depósito"),
            ("paquete", "Cómo funciona el paquete de bienvenida de Cloudbet", "Paquete"),
            ("retiros", "Retiros en Cloudbet", "Retiros"),
            ("kyc", "KYC, registro y países", "KYC"),
            ("juegos", "Juegos y Plinko", "Juegos"),
            ("licencia", "Licencia", "Licencia"),
            ("faq", "Preguntas", "Preguntas"),
            ("fuentes", "Fuentes y fechas", "Fuentes"),
            ("comparacion-title", "Comparación declarada", "Comparación"),
            ("otros", "Otros casinos", "Otros"),
        ],
        "sections_html": """<section class="block" aria-labelledby="giros">
          <h2 id="giros">¿Cloudbet da giros gratis?</h2>
          <div class="prose">
            <p>No como parte del paquete de bienvenida. Según los términos de free spins de Cloudbet (leídos el 23 dic 2026):</p>
            <ul>
              <li>Los giros solo los recibe quien fue avisado por Cloudbet o usó un código válido. Cloudbet decide cuántos da.</li>
              <li>Duran 7 días desde que se acreditan, salvo que el menú Rewards diga otra cosa.</li>
              <li>Lo que ganas entra como fondos de bono. Una vez activado ese bono tienes 24 horas para cumplir su requisito de apuesta.</li>
              <li>Las apuestas en slots cuentan 100%, otros juegos de casino 10% y los juegos provably fair no cuentan.</li>
              <li>Piden verificar el teléfono.</li>
              <li>Perú, Nicaragua, Panamá y Cuba están en su lista de países excluidos de las ofertas de giros.</li>
              <li>El 23 dic 2026 su página de promociones no mostraba una oferta pública de giros gratis, así que no hay un dato público de cuántos da ni con qué requisito.</li>
            </ul>
          </div>
        </section>
        <section class="block" aria-labelledby="sin-deposito">
          <h2 id="sin-deposito">¿Cloudbet tiene bono sin depósito?</h2>
          <div class="prose">
            <p>El 23 dic 2026 no encontramos un bono sin depósito entre las promociones publicadas de Cloudbet. Sus términos (§8.7, leídos el 23 dic 2026) solo traen una regla general: las ganancias de un bono sin depósito se retiran después de cumplir su requisito de apuesta y las condiciones de la oferta, como un depósito mínimo. Su ayuda dice que no tiene un bono de depósito tradicional, sino el paquete de bienvenida. Si alguien te ofrece un bono a cambio de pagar para retirar, lee la guía sobre <a href="/guias/pagar-para-retirar-bono-falso/">bonos falsos que piden pagar para retirar</a>.</p>
          </div>
        </section>
        <section class="block" id="bono" aria-labelledby="paquete">
          <h2 id="paquete">Cómo funciona el paquete de bienvenida de Cloudbet</h2>
          <div class="prose">
            <p>Según los términos de Cloudbet (§8.4) y la ayuda del paquete (leídos el 23 dic 2026):</p>
            <ul>
              <li>Tope de 2.500 USD. Los 30 días empiezan con la primera apuesta después del primer depósito (§8.4.2).</li>
              <li>Se activa con el primer depósito de cualquier monto, sin código. Aplica a quien se registró desde las 08:00 UTC del 2 ene 2025 y no recibió otra oferta de alta.</li>
              <li>Casino: 10% de la ventaja de la casa en cada apuesta de casino elegible, y cash drops diarios. Deportes: un cash drop por semana, que se desbloquea el viernes. Las apuestas de deportes no suman rakeback.</li>
              <li>Una parte del rakeback se acredita directo y el resto pasa al Rewards Calendar. Lo del calendario se desbloquea a las 00:00 UTC y hay que reclamarlo en 24 horas o se pierde.</li>
            </ul>
            <p class="bar"><span class="a">Se acredita en el saldo</span><span class="b">Calendario: reclamar en 24 horas</span></p>
            <ul>
              <li>Al terminar llega el Cash Vault. El paquete acaba a los 30 días o al llegar a 2.500 USD, lo que pase primero. Se calcula en USDT. Los términos no publican un requisito de apuesta para el paquete.</li>
            </ul>
          </div>
        </section>
        <section class="block" id="plata" aria-labelledby="retiros">
          <h2 id="retiros">Retiros en Cloudbet</h2>
          <span id="como-retirar"></span>
          <div class="prose">
            <p>Según la ayuda de Cloudbet y sus términos (leídos el 23 dic 2026):</p>
            <ul>
              <li>El retiro en cripto se pide desde el perfil, en Withdraw. Antes de confirmar muestra la comisión de la red. El mínimo cambia según la cripto.</li>
              <li>Una vez confirmado, dice que suele ser al instante. La confirmación llega por email o por Telegram, según cómo te registraste.</li>
              <li>Tope diario: sin nivel 2, 2.200 USD por día. Con nivel 2, sin tope diario; los retiros grandes pasan por una revisión extra. El tope de 2.200 USD sigue mientras los documentos están en revisión.</li>
              <li>Los términos (§8.8) piden apostar al menos el total de los depósitos, y Cloudbet puede reducir ese requisito.</li>
              <li>La ayuda de playthrough pide 100% de depósitos y tips cobrados si no estás verificado, y 25% si lo estás. Solo cuentan apuestas ya liquidadas. Las dos páginas siguen publicadas; no las conciliamos.</li>
            </ul>
            <aside class="band"><p class="k">Lo que conviene saber</p><p>Los términos piden apostar al menos el total de los depósitos. La ayuda pide 100% sin verificar y 25% verificado. Las dos páginas siguen publicadas.</p></aside>
            <p>Guías: <a href="/retiros/">retiros</a>, <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda un retiro cripto</a> y <a href="/guias/retiro-pendiente-en-revision/">retiro pendiente o en revisión</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="kyc">
          <h2 id="kyc">KYC, registro y países</h2>
          <div class="prose">
            <p>El nivel 2 es documento con foto, prueba de domicilio y verificación de rostro, según la ayuda de niveles, leída el 23 dic 2026. Los términos (§21.1.5, leídos el 23 dic 2026) exigen verificar la identidad cuando los depósitos acumulados llegan a 2.200 USD o los superan, y pueden pedirla en cualquier momento. Sin nivel 2, la ayuda publica un tope de 2.200 USD en depósitos acumulados y de 2.200 USD de retiro por día.</p>
            <p>La lista de jurisdicciones restringidas, términos §7.1.3 y ayuda, leídos el 23 dic 2026, incluye a Cuba (además de Estados Unidos y sus territorios, y Curazao); no nombra otros países de habla hispana de Latinoamérica. La misma cláusula excluye cualquier lugar donde la oferta sea ilícita, y deja en ti confirmar si el juego es legal donde estás. Eso es lo que publica el operador, no una licencia local. Una licencia offshore no es una licencia local de tu país.</p>
            <p>En la tabla de Swapped, el método para México es SPEI; el de Colombia, PSE; el de Chile, Khipu o Webpay. Brasil figura con Pix. Argentina y Perú no están en esa tabla. Es comprar cripto con un tercero, no un depósito en moneda local en Cloudbet. Ayuda de métodos de pago, leída el 23 dic 2026.</p>
            <p>Registro, países y KYC, con el detalle: <a href="/guias/cloudbet-registro-paises-kyc/">registro, países y KYC de Cloudbet</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="juegos">
          <h2 id="juegos">Juegos y Plinko</h2>
          <div class="prose">
            <p>Cloudbet tiene casino, slots y juegos propios como Plinko. Niveles, RTP declarado y cómo verificar una tirada: <a href="/guias/plinko-cloudbet/">Plinko en Cloudbet</a>.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="licencia">
          <h2 id="licencia">Licencia</h2>
          <div class="prose">
            <p>Cloudbet publica Curaçao Gaming Authority, OGL/2024/328/0599, a nombre de Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. Esta ficha no pone puntaje y no abre un depósito. +18. Ayuda de licencias, leída el 23 dic 2026.</p>
          </div>
        </section>
        <section class="block" aria-labelledby="fuentes">
          <h2 id="fuentes">Fuentes y fechas</h2>
          <div class="prose">
            <ul>
              <li><a href="https://www.cloudbet.com/en/help/terms" target="_blank" rel="noopener">Términos de Cloudbet</a>, leídos el 23 dic 2026.</li>
              <li><a href="https://www.cloudbet.com/en/support/articles/249240-how-does-the-welcome-package-work" target="_blank" rel="noopener">Welcome Package</a>, <a href="https://www.cloudbet.com/en/support/articles/596040-do-you-offer-a-first-deposit-bonus" target="_blank" rel="noopener">bono de depósito</a>, <a href="https://www.cloudbet.com/en/support/articles/522553-how-to-collect-rewards-from-the-rewards-calendar" target="_blank" rel="noopener">calendario</a>, <a href="https://www.cloudbet.com/en/promotions/general/welcome-package" target="_blank" rel="noopener">página del paquete</a>, <a href="https://www.cloudbet.com/en/promotions" target="_blank" rel="noopener">promociones</a> y <a href="https://www.cloudbet.com/en/promotions/casino/freespin-terms" target="_blank" rel="noopener">free spins</a>, leídos el 23 dic 2026.</li>
              <li><a href="https://www.cloudbet.com/en/support/articles/101693-in-which-jurisdictions-is-cloudbet-not-available" target="_blank" rel="noopener">Jurisdicciones</a>, <a href="https://www.cloudbet.com/en/support/articles/703235-does-cloudbet-accept-casino-players-from-south-america" target="_blank" rel="noopener">Sudamérica</a>, <a href="https://www.cloudbet.com/en/support/articles/415596-what-are-cloudbet-s-verification-levels" target="_blank" rel="noopener">niveles</a>, <a href="https://www.cloudbet.com/en/support/articles/103199-what-is-my-maximum-daily-withdrawal-limit-on-cloudbet" target="_blank" rel="noopener">tope diario</a>, <a href="https://www.cloudbet.com/en/support/articles/420121-playthrough-requirement-when-withdrawing" target="_blank" rel="noopener">playthrough</a>, <a href="https://www.cloudbet.com/en/support/articles/103213-how-do-i-withdraw-funds-from-my-cloudbet-account" target="_blank" rel="noopener">cómo retirar</a>, <a href="https://www.cloudbet.com/en/support/articles/103366-which-payment-methods-does-cloudbet-accept" target="_blank" rel="noopener">métodos de pago</a> y <a href="https://www.cloudbet.com/en/support/articles/107963-what-gambling-licenses-does-cloudbet-have" target="_blank" rel="noopener">licencias</a>, leídos el 23 dic 2026.</li>
              <li><a href="https://www.cloudbet.com/es/support/articles/103215-se-requiere-un-minimo-de-deposito" target="_blank" rel="noopener">Depósito mínimo</a> y <a href="https://www.cloudbet.com/es/support/articles/103336-cual-es-la-apuesta-minima" target="_blank" rel="noopener">apuesta mínima</a>, ayuda en español, verificadas el 23 nov 2026.</li>
            </ul>
          </div>
        </section>""",
        "faqs": [
            (
                "¿Cuál es el depósito mínimo en Cloudbet?",
                "Depende de la cripto y de la red. Su ayuda en español, verificada el 23 nov 2026, dice primero: \"Todos los depósitos deben ser de mínimo $1 USD\". Más abajo, la misma página dice: \"La mayoría está por debajo de $1 USD (por lo general de $0,10 a $0,50 USD o su equivalente)\". Las dos frases siguen publicadas y no las conciliamos. El monto mínimo exacto de cada moneda se ve en la pantalla de depósito.",
            ),
            (
                "¿Cuál es la apuesta mínima en Cloudbet?",
                "En deportes, su ayuda en español, verificada el 23 nov 2026, dice que la apuesta mínima estándar es de 0,10 USD o su equivalente. Sus términos, en la misma lectura del 23 nov 2026, dan otra cifra. Las dos páginas no coinciden. En casino no encontramos un mínimo general publicado.",
            ),
            (
                "¿Puedo depositar en Cloudbet en moneda local?",
                "Según su ayuda de métodos de pago, leída el 23 dic 2026, Cloudbet acepta depósitos en cripto. Si no tienes cripto, la compra pasa por Swapped, un tercero. Su tabla lista SPEI en México, PSE en Colombia y Khipu o Webpay en Chile. Argentina y Perú no figuran. Comprar cripto con un tercero no es un depósito en moneda local en Cloudbet. +18.",
            ),
            (
                "¿Qué licencia publica Cloudbet?",
                "La ayuda de licencias, leída el 23 dic 2026, nombra Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. El enlace de afiliado de esta ficha no está activo. +18.",
            ),
            (
                "¿Cloudbet pide KYC para retirar?",
                "Sin nivel 2, la ayuda leída el 23 dic 2026 publica topes de 2.200 USD en depósitos acumulados y 2.200 USD de retiro por día. Los términos, §21.1.5, leídos el mismo día, exigen verificar cuando los depósitos acumulados llegan a 2.200 USD, y pueden pedirla en cualquier momento.",
            ),
            (
                "¿Desde qué países restringe Cloudbet el registro?",
                "Sus términos, §7.1.3, y su ayuda de jurisdicciones, leídos el 23 dic 2026, publican la lista restringida. Entre los países de habla hispana de Latinoamérica nombra a Cuba (y también incluye a Estados Unidos y sus territorios, y a Curazao). La misma cláusula excluye cualquier lugar donde la oferta sea ilícita. La lista completa está en la guía de registro, países y KYC. Revisar la ley local es responsabilidad tuya. +18.",
            ),
        ],
    },
    "roobet": {
        "name": "Roobet",
        "h1": "Roobet: ficha de casino",
        "title": "Roobet: licencia, KYC y rakeback (ficha) | Planeta Ruleta",
        "description": "Instant rakeback y +10% por 24 h al registrarse. Licencia de Curaçao según sus términos. Una licencia offshore no es una licencia local de tu país. +18.",
        "modified": "2026-11-04",
        "lede": [
            "Roobet está en Casinos como operador crypto/offshore. El help declara instant rakeback y, al registrarse, un boost de +10% durante 24 horas.",
            "Esta ficha no pone nota ni abre un depósito. La licencia sale de sus términos (§1) y del pie de su home; el sportsbook, de su home (verificados el 31 oct 2026). No tenemos captura del registro del regulador de Curaçao para ese número. Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Raw Entertainment B.V., Reg No 157205, según sus términos y el pie de su home (31 OCT 2026)."),
            ("Licencia", "\"licensed to conduct online gaming operations by the Government of Curacao\", OGL/2024/687/0427, según el pie de su home; sus términos (§1) dan el mismo número (31 OCT 2026). Sin captura del registro del regulador. El artículo Welcome dice \"fully licensed and regulated\" y no nombra autoridad ni número (31 OCT 2026). Una licencia offshore no es una licencia local de tu país."),
            ("Monedas", "La celda de la tabla es la clase crypto · fiat+Swapped. El help de depósito nombra criptos; no las copiamos como catálogo. Redes: no verificado · 03 OCT 2026."),
            ("Idiomas", "no verificado · 03 OCT 2026. Esta ficha está en español de Latinoamérica; eso no dice qué idiomas publica el operador."),
            ("Última revisión", "Bono, KYC y métodos de la fila: 30 SEP 2026. Licencia y sportsbook verificados el 31 OCT 2026: ver filas de arriba. Heat Check: 22 OCT 2026."),
        ],
        "fuentes": [
            ("roobet.com", "https://roobet.com/"),
            ("/sports", "https://roobet.com/sports"),
            ("Rewards", "https://help.roobet.com/en/articles/9546773-rewards-explained"),
            ("Level 2", "https://help.roobet.com/en/articles/14709132-level-2-verification"),
            ("Depósito crypto", "https://help.roobet.com/en/articles/4665363-depositing-to-roobet-using-cryptocurrency"),
            ("Depósito con Swapped", "https://help.roobet.com/en/articles/11979123-how-to-deposit-using-swapped"),
            ("Welcome", "https://help.roobet.com/en/articles/4901197-welcome"),
            ("Heat Check", "https://roobet.com/promotions/nba-heat-check"),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "El help declara fiat y crypto, y compra de cripto vía Swapped (tarjeta, Apple Pay y Google Pay). La celda de la ficha se queda en la clase crypto · fiat+Swapped.",
            "Moneda local, país por país (ayuda y T&C de Roobet, verificados el 15 OCT 2026). Argentina: depósito por \"Bank Transfer\" desde la opción \"Cash\", con tu número de DNI. Transfieres el monto exacto a los datos bancarios que te muestran, y la acreditación puede tardar hasta 1 hora (ayuda \"Bank Transfer Argentina Deposit\", 18 JUN 2025). Ese artículo no dice moneda ni límites. Retiro con AstroPay: se pide desde \"Cash\" con el número de teléfono de tu cuenta AstroPay (ayuda, 24 JUL 2026). Ese artículo no lista países. México, Chile, Colombia y Perú: no encontramos un artículo de moneda local (búsqueda del 15 OCT 2026). Comisiones fiat, según los T&C: 1% de comisión en todos los depósitos FIAT exitosos, descontado del monto depositado (9.7); y si llegas a 10 o más retiros fiat en 30 días corridos, pagas un 2% por cada retiro adicional, incluido el décimo (10.8). Además, el proveedor de pago puede cobrar lo suyo (9.3). Nicaragua figura entre los territorios restringidos de Roobet (T&C 3.5 y ayuda del 25 AGO 2026). Aparte, varios proveedores de juegos bloquean países de la región según el proveedor o el juego: Argentina (a veces solo algunas provincias), Chile, Colombia, Ecuador, México, Perú y Uruguay aparecen en esa lista (ayuda \"Regional restrictions by game provider\", 1 SEP 2026). Eso limita juegos, no la cuenta. Pagar en moneda local no es una licencia local. Fuente: ayuda y T&C de Roobet.",
            "El artículo de depósito en cripto nombra un conjunto de monedas. No entra como catálogo de la tabla ni como lista de redes. Redes: no verificado · 03 OCT 2026.",
            "El retiro de la fila sigue sin dato. Pagar en moneda local no es una licencia local.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><div class="prose"><p>Guías con la lectura del 16 dic 2026: <a href="/retiros/">retiros</a>, <a href="/guias/txid-y-red-equivocada/">TXID y red equivocada</a> y <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda</a>, <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a> y <a href="/guias/retiro-en-revision-y-rechazo/">por qué rechazan o demoran</a>.</p></div>',
        "bono": [
            "Chip de la fila: Instant rakeback, un porcentaje de lo apostado, reclamable cada 30 minutos y sin vencimiento. Al registrarse hay un boost de +10% durante 24 horas sobre ese rakeback. No es un match de depósito. El artículo no publica un Nx. Help de rewards, rechequeo 03 OCT 2026.",
            "Heat Check (página de la promo, captura 22 OCT 2026) es una señal aparte: hasta 1.110 USD en free bets, no en efectivo, apuesta mínima 10 USD a cuota 1,70 o más. El encabezado dice 4 NOV y los términos dicen 3 NOV, sin zona horaria: verifica la fecha en los términos. No reemplaza el chip.",
        ],
        "kyc": "KYC declarado en Level 2 (help del 23 jul 2026): pasaporte, licencia de conducir o documento de gobierno, con captura de frente y dorso. Ese artículo no da un umbral. Cuándo lo exigen: no verificado · 03 OCT 2026. Fuente: help.roobet.com.",
        "offshore": "Según sus términos (§1) y el pie de su home (verificados el 31 oct 2026), Raw Entertainment B.V. tiene licencia del Gobierno de Curaçao, OGL/2024/687/0427. Es lo que declara el operador; no tenemos captura del registro del regulador de Curaçao para ese número. \"Fully licensed and regulated\" en el artículo Welcome no nombra un registro (verificado el 31 oct 2026). Una licencia offshore no es una licencia local de tu país. La misma home lista \"Sportsbook\" y \"Sports Betting\"; no abrimos el sportsbook con sesión iniciada. Esta ficha no rankea operadores y no explica cómo evadir un bloqueo. +18.",
        "senales": [
            {
                "id": "bono-roobet-heat-check-2026-10-22",
                "date": "2026-10-22",
                "when": "22 OCT 2026 · Bono",
                "title": "Heat Check: hasta $1.110 en apuestas gratis, por rachas",
                "line": "Página de la promo, captura 22 OCT 2026. Mínimo $10 a cuota 1,70. No es efectivo. El encabezado y los términos no coinciden en la fecha: verifica la fecha en los términos. No es el chip de rakeback.",
            },
        ],
        "faqs": [
            (
                "¿El +10% de Roobet es un match de depósito?",
                "No. El help de rewards lo publica como un boost de bienvenida de +10% durante 24 horas sobre el instant rakeback. El instant rakeback es un porcentaje de lo apostado, se reclama cada 30 minutos y no vence. Ese artículo no publica un Nx.",
            ),
            (
                "¿Roobet tiene sportsbook?",
                "Su home (verificada el 31 oct 2026) lista \"Sportsbook\" y \"Sports Betting\". No abrimos el sportsbook con sesión iniciada ni revisamos sus mercados.",
            ),
            (
                "¿Qué licencia publica?",
                "Según sus términos (§1) y el pie de su home (verificados el 31 oct 2026), Raw Entertainment B.V. tiene licencia del Gobierno de Curaçao, OGL/2024/687/0427. Es lo que declara el operador; no tenemos captura del registro del regulador de Curaçao para ese número. Una licencia offshore no es una licencia local de tu país. +18.",
            ),
            (
                "¿Hay enlace de afiliado o depósito por CBU?",
                "No. El espacio de afiliado dice enlace de afiliado no activo. La celda de métodos es crypto · fiat+Swapped, no un cajero por CBU. El retiro de la ficha sigue sin dato.",
            ),
        ],
    },
    "duelbits": {
        "name": "Duelbits",
        "h1": "Duelbits: ficha de casino",
        "title": "Duelbits: licencia, KYC y métodos (ficha) | Planeta Ruleta",
        "description": "Duelbits: licencia CGA OGL/2024/1507/0838. Sin puntaje. Una licencia offshore no es una licencia local de tu país. +18.",
        "modified": "2026-11-04",
        "published": "2026-10-24",
        "lede": [
            "Duelbits es un casino cripto con licencia de Curaçao. El certificado de la Curaçao Gaming Authority muestra la licencia OGL/2024/1507/0838 como activa, a nombre de Liquid Entertainment N.V. No es una licencia de México ni de Argentina.",
            "Depósitos y retiros en cripto; no hay método en pesos mexicanos ni argentinos. Sin nota y sin enlace de afiliado. Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Liquid Entertainment N.V., Curaçao, número 153298. Centro de ayuda del operador, artículo \"Fast Facts\" (help.duelbits.io, 16780663), 24 OCT 2026."),
            ("Licencia", "Curaçao Gaming Authority, OGL/2024/1507/0838, otorgada el 01/11/2024, estado activo, leído en cert.cga.cw (24 OCT 2026). Una licencia offshore no es una licencia local de tu país. En duelbits.io, una fuente de terceros (rollshark) nombra una licencia de Anjouan, ALSI-112310013-FI5. La renovación después del 12 OCT 2026 no está verificada. No es el dato principal."),
            ("Monedas", "BTC, ETH, LTC, SOL, XRP, DOGE, TRX, BNB, USDT, USDC, DAI, SHIB, APE y TRUMP. El depósito fiat, cuando existe, es una compra de cripto con un tercero (PIX en Brasil, tarjetas y otros). No hay un método fiat de México ni de Argentina en la lista; MXN, ARS y CLP solo se muestran como moneda de referencia. Los retiros son solo en cripto. Redes: no verificado · 24 OCT 2026. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país."),
            ("Idiomas", "El operador incluye español entre los idiomas. Soporte declarado: chat 24/7 y support@duelbits.com. El chat en español no está verificado · 24 OCT 2026."),
            ("Última revisión", "24 OCT 2026. Términos §5.3 y §7.3: 25 NOV 2026. Los hechos salen de la ayuda, de los términos (§5.3 y §7.3), del certificado CGA y, donde se indica, de fuentes de terceros."),
        ],
        "fuentes": [
            ("duelbits.com", "https://duelbits.com/"),
            ("Términos", "https://duelbits.com/en/tos"),
            ("help.duelbits.io", "https://help.duelbits.io/"),
            ("cert.cga.cw", "https://cert.cga.cw/"),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "La lista de cripto de esta revisión es BTC, ETH, LTC, SOL, XRP, DOGE, TRX, BNB, USDT, USDC, DAI, SHIB, APE y TRUMP. El depósito en moneda fiat, cuando existe, es una compra de cripto con un tercero (PIX en Brasil, tarjetas y otros). No hay un método de depósito en pesos mexicanos ni en pesos argentinos. MXN, ARS y CLP solo se muestran como moneda de referencia. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            "Los retiros son solo en cripto. Términos §5.3, verificado el 25 nov 2026: hay que apostar al menos el 10 % del depósito antes de retirar. Es una condición, no un plazo. Términos §7.3, verificado el 25 nov 2026: los plazos de retiro son solo indicativos y no están garantizados. Sobre el tiempo, la ayuda dice que los retiros suelen procesarse al instante o en pocos minutos, sujetos a revisiones de seguridad o congestión de la red (artículos 16780663 y 16798784, verificado el 30 oct 2026).",
            "Países aceptados, según el centro de ayuda (artículo 16451925, que toma la lista de los términos §3.2): México, Argentina, Colombia, Chile, Perú y Brasil. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país. La lista de restringidos incluye España y Estados Unidos, y también Aruba, Australia, Bélgica, Bonaire, Cuba, Curaçao, Francia, Irán, Italia, Myanmar, Países Bajos, Corea del Norte, Portugal, Saba, Singapur, San Eustaquio (Statia), San Martín (St Martin), Sudán, Siria, Reino Unido, Yemen, y Crimea, Donetsk y Luhansk. Que acepte jugadores de México o Argentina no es una licencia local.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><div class="prose"><p>Guías con la lectura del 16 dic 2026: <a href="/retiros/">retiros</a>, <a href="/guias/minimo-de-retiro-cripto/">mínimo de retiro</a> y <a href="/guias/txid-y-red-equivocada/">TXID y red equivocada</a>, <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a> y <a href="/guias/retiro-en-revision-y-rechazo/">por qué rechazan o demoran</a>.</p></div>',
        "bono": [
            "Las cifras de rakeback del centro de ayuda no cuadran. La página \"Fast Facts\" (16780663) dice 5% en cada ventana (instantáneo, diario, semanal y mensual) y, a la vez, un máximo recurrente del 25%. Otro artículo (5351533) reparte las ventanas de otra forma. No elegimos una cifra. El programa VIP se llama Ace's Lounge. Verificado el 24 OCT 2026.",
            "Una fuente de terceros (rollshark, términos de julio de 2026) describe un bono de bienvenida en giros, sin bono sobre el depósito. No lo leímos en Duelbits y no es el dato principal.",
        ],
        "kyc": "KYC: según el centro de ayuda (artículo 16335255, 24 OCT 2026), la verificación reforzada se hace en general al llegar a unos 2.000 EUR acumulados en depósitos o retiros, y Duelbits puede pedirla en cualquier momento. El centro de ayuda dice que el saldo se pierde tras 12 meses seguidos sin actividad (artículo 17027063) y que no ofrece límites de depósito (artículo 16758548). Sí ofrece autoexclusión por 1 semana, 1 mes, 6 meses o de forma permanente (Fast Facts, 16780663).",
        "riesgo_html": "<p><b>Seguridad.</b> En febrero de 2024 y en septiembre de 2026 hubo incidentes en billeteras de Duelbits; según se informó, los fondos de los jugadores no se vieron afectados.</p>",
        "offshore": "Según el certificado de la CGA, la licencia OGL/2024/1507/0838 de Duelbits está activa. El centro de ayuda del operador nombra a Liquid Entertainment N.V. Una licencia offshore no es una licencia local de tu país. Esta ficha no rankea operadores y no explica cómo evadir un bloqueo. +18.",
        "senales": [],
        "faqs": [
            (
                "¿Qué licencia publica Duelbits?",
                "El certificado de la Curaçao Gaming Authority muestra la licencia OGL/2024/1507/0838 como activa, otorgada el 01/11/2024 a Liquid Entertainment N.V. (153298). Es una licencia de Curaçao. Una licencia offshore no es una licencia local de tu país. +18.",
            ),
            (
                "¿Hay depósito en pesos de México o Argentina?",
                "No hay un método fiat de México ni de Argentina en la lista verificada el 24 OCT 2026. MXN, ARS y CLP solo se muestran como moneda de referencia. El depósito fiat, cuando existe, es una compra de cripto con un tercero. Los retiros son solo en cripto.",
            ),
            (
                "¿En qué países no se puede usar?",
                "Según el centro de ayuda (artículo 16451925), la lista de países restringidos incluye, entre otros, Estados Unidos, Reino Unido, España, Francia e Italia. México, Argentina, Colombia, Chile, Perú y Brasil figuran como aceptados. Que acepte un país no es una licencia local. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            ),
            (
                "¿Hay enlace de afiliado?",
                "No. El espacio está en la ficha y dice enlace de afiliado no activo. Esta página no abre una puerta de depósito.",
            ),
        ],
    },
    "goated": {
        "name": "Goated",
        "h1": "Goated: ficha de casino",
        "title": "Goated: licencia, KYC y retiro (ficha) | Planeta Ruleta",
        "description": "Goated: licencia de Anjouan ALSI-202411063-FI2, KYC Nivel 1 antes del depósito y retiro 1x. Sin puntaje. Una licencia offshore no es una licencia local de tu país. +18.",
        "modified": "2026-12-23",
        "published": "2026-12-23",
        "reviewed": "2026-12-23",
        "lede": [
            "Goated es un casino cripto operado por Mirai Kaze Ltd. Los términos nombran la licencia de Anjouan ALSI-202411063-FI2. Una licencia de Anjouan no es una licencia local de ningún país de Latinoamérica.",
            "El 21 dic 2026 Dana White anunció la compra. El precio, el vendedor y el porcentaje de participación no se revelaron. Sin nota y sin enlace de afiliado. Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Mirai Kaze Ltd, registro 16180, Hamchako, Mutsamudu, Anjouan. Términos de Goated, leídos el 23 dic 2026."),
            ("Licencia", "Anjouan, ALSI-202411063-FI2. Registro oficial verificado el 23 dic 2026: del 4 nov 2024 al 3 nov 2027. Observación del registro, no confirmación de validez jurídica. Una licencia de Anjouan no es una licencia local de tu país."),
            ("Monedas", "USDC en Ethereum, Solana y BNB Smart Chain. USDT en Ethereum, Solana, Tron y BNB Smart Chain. BTC, ETH, SOL, XRP con tag obligatorio, TRX, LTC y BNB. Compra con tarjeta vía Onramper. Métodos de pago locales de LatAm: no declarado en la ayuda de Goated (leída el 23 dic 2026). Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país."),
            ("Idiomas", "La ayuda y el sitio, leídos el 23 dic 2026, están en inglés, japonés, portugués y ruso. No hay interfaz en español."),
            ("Última revisión", "23 dic 2026. Términos, ayuda de países, KYC, depósitos, bono, VIP y Dana Race, y el registro de Anjouan."),
        ],
        "fuentes": [
            ("goated.com", "https://www.goated.com/"),
            ("Términos", "https://www.goated.com/policies/terms"),
            ("Ayuda: países", "https://www.goated.com/help/article/19194853-where-can-i-play-on-goated"),
            ("Ayuda: depósitos", "https://www.goated.com/help/article/9378854-deposits-and-withdrawals-on-goated"),
            ("Registro de Anjouan", "https://anjouangaming.com/license-register/"),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "Según la ayuda de depósitos y retiros, leída el 23 dic 2026: USDC en Ethereum, Solana y BNB Smart Chain; USDT en Ethereum, Solana, Tron y BNB Smart Chain; BTC, ETH, SOL, XRP con destination tag obligatorio, TRX, LTC y BNB. Si no tienes cripto, Wallet y Buy crypto abre Onramper para pagar con tarjeta o transferencia. Los precios y métodos de Onramper varían por país. Métodos de pago locales de LatAm: no declarado en la ayuda de Goated (leída el 23 dic 2026). Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            "Cada retiro pide el código de dos factores. La comisión de red se cobra aparte del monto. Según la ayuda de coin mixing, leída el 23 dic 2026, hay que apostar el 100% de cada depósito antes de retirar o enviar propinas. El umbral de revisión manual: no declarado en la ayuda de Goated (leída el 23 dic 2026). El estado actual de un token $GOATED: no declarado en la ayuda de Goated (leída el 23 dic 2026).",
            "Lista propia de Goated, ayuda del 21 dic 2026, leída el 23 dic 2026: bloqueo por IP en Estados Unidos, Reino Unido, Australia, Países Bajos y España. Hay 24 jurisdicciones donde no se puede completar la verificación Nivel 1; de la región LatAm figuran Cuba y Puerto Rico. México, Colombia, Perú, Chile, Argentina, Brasil, Uruguay, Ecuador y Venezuela no aparecen en esa lista propia. Que un país no figure no es una licencia local. Situación regulatoria local de esos países: no verificado. Los términos §7.4, leídos el 23 dic 2026, tratan como incumplimiento ocultar la ubicación. Esta ficha no explica cómo evadir un bloqueo.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><p>Guía de esta sala: <a href="/guias/goated-casino/">Goated Casino: licencia, países, KYC y retiro</a>. Mapas generales: <a href="/retiros/">retiros</a>, <a href="/guias/minimo-de-retiro-cripto/">mínimo de retiro</a> y <a href="/guias/txid-y-red-equivocada/">TXID y red equivocada</a>.</p>',
        "bono": [
            "Según la ayuda del bono de primer depósito, leída el 23 dic 2026: 100% hasta $1.000 USD, depósito mínimo $20, hay que pedirlo a soporte en vivo antes de apostar. Rollover x35 sobre depósito más bono. La contribución es apuesta x (ventaja de la casa / 0,04). Apuesta máxima $10 durante el rollover. Las apuestas deportivas no cuentan.",
            "Rakeback desde Bronze 1. La tasa base no está declarada en la ayuda de Goated (leída el 23 dic 2026). Boosts: +15% por 24 h al registrarse, +20% por 72 h con código referido, +10% por 1 h tras el bono diario, semanal o mensual. Lossback estándar de 5% sobre pérdida neta desde Platinum, y uno único en Gold si wallet y vault suman $10 o menos.",
        ],
        "kyc": "Según la ayuda de verificación, leída el 23 dic 2026: el Nivel 1 pide nombre legal completo, fecha de nacimiento y dirección, y es obligatorio antes de depositar, retirar o usar vault. El Nivel 2 (documento de identidad) y el Nivel 3 (comprobante de domicilio) solo se piden si el equipo lo solicita. Mientras tanto, los retiros quedan pausados hasta aprobar.",
        "offshore": "Según los términos de Goated, leídos el 23 dic 2026, el operador es Mirai Kaze Ltd y la licencia es ALSI-202411063-FI2 de Anjouan. El registro oficial, verificado el 23 dic 2026, la lista del 4 nov 2024 al 3 nov 2027. Una licencia offshore no es una licencia local de tu país. Esta ficha no rankea operadores y no explica cómo evadir un bloqueo. +18.",
        "senales": [
            {
                "id": "lobby-goated-dana-race-2026-12-23",
                "date": "2026-12-23",
                "when": "23 DIC 2026",
                "title": "Goated: Dana White anuncia la compra y abre la Dana Race de $1.000.000",
                "line": "Termina el 4 de febrero. 10:00 de México, 11:00 de Colombia y Perú, 13:00 de Argentina. Cierre publicado: 4 feb 2027 16:00 UTC. Precio, vendedor y porcentaje de participación no se revelaron.",
            }
        ],
        "faqs": [
            (
                "¿Qué licencia publica Goated?",
                "Los términos nombran a Mirai Kaze Ltd, registro 16180, y la licencia de Anjouan ALSI-202411063-FI2. El registro oficial, verificado el 23 dic 2026, la lista del 4 nov 2024 al 3 nov 2027. Una licencia de Anjouan no es una licencia local de tu país. +18.",
            ),
            (
                "¿Goated pide KYC antes del primer depósito?",
                "Sí. Según la ayuda, leída el 23 dic 2026, el Nivel 1 (nombre legal, fecha de nacimiento y dirección) es obligatorio antes de depositar, retirar o usar vault. El Nivel 2 y el Nivel 3 solo si el equipo lo pide.",
            ),
            (
                "¿Hay métodos de pago locales de LatAm?",
                "No declarado en la ayuda de Goated (leída el 23 dic 2026). La ayuda lista cripto y compra con tarjeta vía Onramper. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            ),
            (
                "¿Hay enlace de afiliado?",
                "No. El espacio está en la ficha y dice enlace de afiliado no activo. Esta página no abre una puerta de depósito.",
            ),
        ],
        "kyc_guide_html": '<div class="prose"><p>Lectura larga: <a href="/guias/goated-casino/">Goated Casino: licencia, países, KYC y retiro</a>. Actualidad del 23 dic 2026: <a href="/actualidad/#lobby-goated-dana-race-2026-12-23">Dana Race</a>.</p></div>',
    },
}


GUIDE_LINKS = """<p>Guías para leer el texto, no para depositar: <a href="/guias/como-leer-una-promo-casino/">cómo leer una promo de casino</a>, <a href="/guias/cashback-rakeback-lossback/">cashback, rakeback y lossback</a>, <a href="/guias/max-bet-contribucion-bono/">max bet y contribución del bono</a>, <a href="/guias/usdt-vs-btc-bankroll/">USDT y BTC en un depósito crypto</a>. Cripto y pagos: <a href="/guias/usdt-trc20-vs-erc20/">USDT en TRC-20 y ERC-20</a>, <a href="/guias/costo-de-enviar-usdt/">el costo de enviar USDT</a>, <a href="/guias/verificar-direccion-de-wallet/">verificar una dirección</a> y <a href="/guias/deposito-cripto-o-tarjeta/">depósito cripto o compra con tarjeta</a>.</p>"""

HERO_SVG = """<svg viewBox="0 0 560 460" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <radialGradient id="glow" cx="62%" cy="46%" r="52%">
            <stop offset="0%" stop-color="#C47A4A" stop-opacity="0.14"/>
            <stop offset="70%" stop-color="#C47A4A" stop-opacity="0.03"/>
            <stop offset="100%" stop-color="#0B1520" stop-opacity="0"/>
          </radialGradient>
        </defs>
        <rect width="560" height="460" fill="url(#glow)"/>
        <g fill="none" stroke="#C47A4A" stroke-width="1" opacity=".42">
          <ellipse cx="348" cy="228" rx="228" ry="86" transform="rotate(-16 348 228)"/>
          <ellipse cx="348" cy="228" rx="176" ry="62" transform="rotate(-16 348 228)" stroke="#E6E1D6" opacity=".55"/>
          <ellipse cx="348" cy="228" rx="128" ry="40" transform="rotate(-16 348 228)"/>
        </g>
        <circle cx="348" cy="228" r="108" fill="none" stroke="#E6E1D6" stroke-width="1" opacity=".22"/>
        <circle cx="348" cy="228" r="74" fill="none" stroke="#C47A4A" stroke-width="1" opacity=".4"/>
        <g transform="translate(268 168)">
          <circle r="58" fill="#0B1520" stroke="#E6E1D6" stroke-width="1.2" opacity=".9"/>
          <circle r="44" fill="none" stroke="#C47A4A" stroke-width="8" stroke-dasharray="3.2 6" opacity=".72"/>
          <circle r="30" fill="none" stroke="#E6E1D6" stroke-width=".9" opacity=".4"/>
        </g>
        <g transform="translate(392 268)">
          <circle r="46" fill="#0B1520" stroke="#E6E1D6" stroke-width="1.15" opacity=".92"/>
          <circle r="34" fill="none" stroke="#C47A4A" stroke-width="6.5" stroke-dasharray="2.8 5.2" opacity=".78"/>
          <circle r="22" fill="none" stroke="#E6E1D6" stroke-width=".8" opacity=".45"/>
        </g>
        <g transform="translate(214 292)">
          <circle r="24" fill="#0B1520" stroke="#C47A4A" stroke-width="1.15"/>
          <circle r="15" fill="none" stroke="#E6E1D6" stroke-width=".8" opacity=".45"/>
        </g>
        <g transform="translate(418 78) rotate(14)">
          <rect width="108" height="148" rx="7" fill="#0B1520" stroke="#E6E1D6" stroke-width="1.15" opacity=".88"/>
          <circle cx="18" cy="20" r="2.4" fill="#C47A4A"/>
          <circle cx="90" cy="128" r="2.4" fill="#C47A4A"/>
          <path d="M54 50 L72 76 L54 102 L36 76 Z" fill="none" stroke="#C47A4A" stroke-width="1.15"/>
        </g>
        <path d="M120 360 H500" stroke="#243040" stroke-width="1"/>
      </svg>"""

# Chips repeat bono labels already on the fichas. Blurbs are the previous index lines.
INDEX_LINES = [
    (
        "rainbet",
        "Rainbet",
        "x40",
        "o un camino sin ese rollover",
        "Welcome con dos caminos. Licencia de Anjouan, según la casa. Retiro sin plazo publicado.",
    ),
    (
        "shuffle",
        "Shuffle",
        "5%",
        "rakeback en casino, Bronze",
        "Rakeback de casino, 5% sobre la ventaja de la casa (Bronze). Level Up es aparte, con números aproximados.",
    ),
    (
        "stake",
        "Stake",
        "3.5%",
        "rakeback con código",
        "Welcome publicado como rakeback 3,5% sobre la ventaja de la casa. La licencia citada es el certificado CGA: el pie del sitio no muestra el número de licencia (verificado el 31 oct 2026).",
    ),
    (
        "cloudbet",
        "Cloudbet",
        "$2.5k",
        "30 días, 10% rakeback",
        "Paquete de hasta 2.500 USD en 30 días y rakeback 10% sobre la ventaja de la casa en casino. Licencia CGA en su ayuda.",
    ),
    (
        "roobet",
        "Roobet",
        "+10%",
        "instant RB · 24 h",
        "Instant rakeback y un boost de +10% por 24 h al registrarse. Licencia de Curaçao y sportsbook según su home (verificada el 31 oct 2026).",
    ),
    (
        "duelbits",
        "Duelbits",
        "CGA",
        "retiros solo en cripto",
        "Certificado OGL/2024/1507/0838, activa. Sin método fiat de México ni Argentina. Las cifras de rakeback de la ayuda no cuadran entre sí.",
    ),
    (
        "goated",
        "Goated",
        "x35",
        "D+B · primer depósito",
        "Bono de primer depósito 100% hasta $1.000, rollover x35. Licencia de Anjouan ALSI-202411063-FI2. KYC Nivel 1 antes del primer depósito.",
    ),
]

GAP = "Huecos marcados a propósito: sin fuente, no hay dato."

# Display layer only. Every figure is already in the ficha prose or the mesa cell.
# A missing figure stays a hueco. Do not add a number here that the prose does not state.
VISUAL = {
    "rainbet": {
        "meta": [
            ("Operador", "crypto/offshore"),
            ("Revisión fila", "25 SEP 2026"),
            ("Actualidad", "26 SEP–22 OCT"),
        ],
        "seals": [
            ("Licencia", ["Anjouan · declarada", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["Fila 25 SEP 2026", "actualidad 26 SEP–22 OCT"]),
        ],
        "facts": [
            ("Bono", "40x o sin ese rollover", "dos caminos; la ayuda muestra solo el 40x"),
            ("Apuesta máxima", "2% o 1%", "las páginas de Rainbet no coinciden"),
            ("Retiro mínimo", "15 USD", "según sus términos"),
            ("KYC", "Pueden pedirlo", "documento, selfie y domicilio"),
        ],
        "bonus_sub": "El chip de la fila es el welcome, no el race.",
        "paths": [
            {
                "lab": "Camino A",
                "big": "x40",
                "title": "Depósito + bono",
                "items": [
                    "100% / 50% / 100% + 20 tiradas",
                    "Mínimo 30 USD · máximo 700 USD por tramo",
                    "Apuesta máxima 2% del depósito según T&C · la ayuda dice 1%",
                    "Slots con RTP mayor a 97,4% fuera",
                ],
            },
            {
                "lab": "Camino B",
                "big": "0×",
                "big_note": " · la ayuda de Rainbet no lo menciona",
                "title": "Sin ese rollover",
                "items": [
                    "Se desbloquea al jugar",
                    "Optar en promotions antes de depositar",
                    "No es el Daily Race",
                ],
            },
        ],
        "paths_caveat": {
            "strong": "Rainbet publica dos versiones (rechequeo 15 OCT 2026).",
            "body": "Camino B: la homepage y su página \"Promotions Terms and Conditions\" muestran dos caminos de welcome (x40 y No Wager Lock); el artículo de ayuda \"First Deposit Promotion\" dice que hay uno solo, el x40. Apuesta máxima con el bono activo: \"Promotions Terms and Conditions\" y la homepage dicen 2% del depósito; el artículo de ayuda \"Deposit Bonus Terms and Conditions\" dice 1%. No sabemos cuál aplica a tu cuenta. Antes de depositar, revisa los T&C vigentes y lo que te muestre tu pestaña de promociones. Fuente: páginas de Rainbet.",
        },
        "hinge_n": "Qué desbloquea",
        "hinge": "Hay que optar en promotions antes de depositar. El Daily Race, el torneo Gates y los RakeBoosts no reemplazan el chip.",
        "boost_row": {
            "lab": "RakeBoosts",
            "val": "RakeBoost +10–20% · no se suman · base no publicada",
            "source": "Rewards overview",
            "href": "https://help.rainbet.com/en/articles/9171035-rewards-overview",
        },
        "rows": [
            (
                "Tipos",
                "Slots citados en el welcome (RTP mayor a 97,4% fuera). Sportsbook declarado.",
                "Catálogo completo: hueco · 03 OCT 2026",
            ),
            (
                "Vistos",
                "Gates of Olympus 2500 (torneo lobby)",
                "Señal 30 SEP · no ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 03 OCT 2026",
                "Pozo de promo observado: $40K Gates",
            ),
        ],
        "side": [
            ("$40K", "Pozo observado", "Gates · 100 lugares · no es welcome"),
            ("200", "Daily Race", "Lugares · pozo total no publicado"),
        ],
        "stages": [
            ("Depósito", "Crypto + fiat", "USDT en FAQ · bank transfer · cards · gift"),
            ("KYC", "ID + selfie", "+ domicilio · Sumsub en el AML"),
            ("Retiro", "1× depósito", "AstroPay en 6 países LatAm"),
            ("Proceso", "Sin plazo publicado", "5 a 15 min no es un plazo garantizado"),
        ],
        "caveat_strong": "Bank transfer ≠ transferencia local.",
        "caveat": "Moneda local ≠ licencia local.",
        "chain": ["ID + selfie", "domicilio", "Sumsub AML"],
        "big": "72 h",
        "big_label": "ventana citada para completar ID",
        "kyc_note": "Verificación hasta 7 días hábiles.",
    },
    "shuffle": {
        "meta": [
            ("Operador", "crypto/offshore"),
            ("Revisión", "rakeback 28 SEP 2026"),
            ("Level Up", "02 OCT 2026"),
        ],
        "seals": [
            ("Licencia", ["CGA · OGL/2024/1337/0628", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["Rakeback 28 SEP 2026", "Level Up 02 OCT 2026"]),
        ],
        "facts": [
            ("Rakeback", "5%", "sobre la ventaja de la casa, Bronze, en casino"),
            ("Level Up", "Aprox.", "2 oct 2026, aparte del rakeback"),
            ("Antes de retirar", "1 vez", "el depósito, según su ayuda"),
            ("KYC", "Documento", "antes del primer retiro"),
        ],
        "bonus_sub": "El dato de bono que la fila defiende es rakeback de casino. El Level Up es otra señal.",
        "paths": [
            {
                "lab": "Chip de la fila",
                "big": "5%",
                "title": "Rakeback casino",
                "items": [
                    "5% del house edge, en cash",
                    "Casino, no sports",
                    "No es un match de depósito",
                    "Se desbloquea al apostar 1.000 USD (Bronze)",
                    "Se reclama en la página VIP",
                ],
            },
            {
                "lab": "Señal aparte",
                "big": "aprox",
                "title": "Level Up",
                "items": [
                    "Rank Up, Level Up Reload y Recent Play",
                    "Montos del escalón 1 publicados como aproximados",
                    "Silver ≈ 25 USD · Gold ≈ 210 USD",
                    "No reemplaza el chip",
                    "Promo 1 nov 2024 → 2 nov 2026",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "Las bases de un bono de primer depósito con rollover no están publicadas. No inventamos un Nx.",
        "rows": [
            (
                "Tipos",
                "Casino (el rakeback) · sportsbook declarado. El rakeback no corre en sports.",
                "Catálogo completo: hueco · 03 OCT 2026",
            ),
            (
                "Vistos",
                "Sin juego nombrado en las señales",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 03 OCT 2026",
                "Level Up no es un pozo",
            ),
        ],
        "side": [
            ("5%", "House edge", "Bronze · cash · casino"),
            ("1×", "Antes de retirar", "Depósito · help coin-mixing"),
        ],
        "stages": [
            ("Depósito", "Crypto + fiat", "ARS: Mercado Pago · NaranjaX · transferencia · tarjeta · Apple Pay · Google Pay"),
            ("KYC", "ID de gobierno", "antes del primer retiro"),
            ("Retiro", "1× depósito", "help coin-mixing"),
            ("Proceso", "Sin plazo", "retiro sin dato publicado"),
        ],
        "caveat_strong": "Pesos por CBU/CVU ≠ casino regulado en Argentina.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["email", "datos", "ID", "domicilio"],
        "big": "Sin dato publicado",
        "big_label": "sin ventana de horas citada",
        "kyc_note": "ID de gobierno antes del primer retiro.",
    },
    "stake": {
        "meta": [
            ("Operador", "crypto/offshore"),
            ("Revisión ficha", "25 SEP 2026"),
            ("Help", "24 AGO 2026"),
        ],
        "seals": [
            ("Licencia", ["Curaçao-class · certificado", "pie sin n.º de licencia · 31 OCT 2026"]),
            ("Revisión", ["Mesa 25 SEP 2026", "help 24 AGO 2026"]),
        ],
        "facts": [
            ("Rakeback", "3,5%", "sobre la ventaja de la casa, con código"),
            ("Ejemplo", "1 BTC", "a 2% de ventaja de la casa, 0,0007 BTC"),
            ("Antes de retirar", "100%", "del depósito"),
            ("KYC", "ID", "foto · cuándo: no verificado"),
        ],
        "bonus_sub": "El welcome desbloquea rakeback. El ejemplo 30x de un deposit-bonus no es el chip.",
        "paths": [
            {
                "lab": "Chip de la fila",
                "big": "3.5%",
                "title": "Rakeback Bronze",
                "items": [
                    "3.5% del house edge",
                    "Con un código",
                    "No es un match con rollover fijo",
                    "Ejemplo: 1 BTC a 2% HE → 0,0007 BTC",
                ],
            },
            {
                "lab": "No es el chip",
                "big": "30x",
                "title": "Ejemplo de deposit-bonus",
                "items": [
                    "El rollover de un deposit-bonus varía",
                    "El help da un ejemplo de 30x",
                    "No fija un producto de match",
                    "No lo copiamos como chip",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "No es un match de depósito con rollover fijo. No hay señal de race ni de level-up en la ficha.",
        "rows": [
            (
                "Tipos",
                "Sportsbook declarado en el help. No pudimos leer stake.com/sports (03 OCT 2026).",
                "Catálogo completo: hueco · 03 OCT 2026",
            ),
            (
                "Vistos",
                "Sin juego nombrado en las señales",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 03 OCT 2026",
                "El ejemplo 1 BTC no es un pozo",
            ),
        ],
        "side": [
            ("3.5%", "House edge", "Welcome · vía código"),
            ("100%", "Del depósito", "Antes de retirar · crypto y fiat"),
        ],
        "stages": [
            ("Depósito", "Crypto + fiat", "moneda local país por país"),
            ("KYC", "ID con foto", "cuándo: no verificado"),
            ("Retiro", "100% depósito", "crypto y moneda local"),
            ("Proceso", "Crypto: sin horas", "moneda local: hasta 3 días hábiles"),
        ],
        "caveat_strong": "Moneda local ≠ licencia local.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["pasaporte", "DNI ambos lados", "licencia ambos lados"],
        "big": "Sin dato publicado",
        "big_label": "cuándo lo exigen: no verificado",
        "kyc_note": "Foto y vigencia de al menos 3 meses. Fuente: help 24 ago 2026.",
    },
    "cloudbet": {
        "meta": [
            ("Operador", "crypto/offshore"),
            ("Bono y retiro", "23 NOV 2026"),
            ("KYC y métodos", "04 NOV 2026"),
            ("Licencia", "03 OCT 2026"),
            ("Países", "25 NOV 2026"),
        ],
        "seals": [
            ("Licencia", ["CGA · OGL/2024/328/0599", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["Bono y retiro 23 NOV 2026", "KYC 04 NOV · licencia 03 OCT"]),
        ],
        "facts": [
            ("Paquete", "Hasta 2.500 USD", "en 30 días, desde la primera apuesta"),
            ("Giros gratis", "No vienen con el bono", "solo si Cloudbet avisa o hay un código válido"),
            ("Rakeback", "10% rakeback en casino", "sobre la ventaja de la casa"),
            ("KYC", "Documento, domicilio y rostro", "nivel 2 de verificación"),
        ],
        "bonus_sub": "Un paquete y un rakeback, no dos caminos para elegir. No hay un Nx publicado.",
        "paths": [
            {
                "lab": "Paquete",
                "big": "$2.5k",
                "title": "Hasta 30 días",
                "items": [
                    "Tope de 2.500 USD",
                    "Empieza con la primera apuesta después del depósito",
                    "No hay un Nx publicado",
                    "Las apuestas de sports no suman rakeback",
                ],
            },
            {
                "lab": "Rakeback",
                "big": "10%",
                "title": "House edge · casino",
                "items": [
                    "10% del house edge en casino elegible",
                    "Terms §8.4",
                    "Monster Mash no es el chip",
                    "El chip es el de la fila",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "No hay un Nx de rollover publicado para este paquete. No inventamos uno. Monster Mash es una señal de lobby y no reemplaza el chip.",
        "rows": [
            ("Tipos", "Sportsbook declarado: /en/sports, título \"Crypto Sports Betting\".", "Casino según la ayuda: Originals, slots, live, mesa, crash y arcade (Plinko incluido); más de 100 estudios · 04 NOV 2026"),
            (
                "Vistos",
                "Monster Mash, 22 OCT 2026",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 03 OCT 2026",
                "Sin pozo observado",
            ),
        ],
        "side": [
            ("$2.5k", "Tope 30 días", "Paquete declarado · no es un Nx"),
            ("10%", "House edge", "Casino · sports no suman"),
        ],
        "stages": [
            ("Depósito", "Crypto + tarjeta", "vía Swapped"),
            ("KYC", "Nivel 2", "documento, domicilio y rostro"),
            ("Retiro", "Sin plazo publicado", "la ficha no publica un plazo"),
            ("Proceso", "Sin plazo publicado", "el marketing de velocidad no es un plazo"),
        ],
        "caveat_strong": "Moneda local ≠ licencia local.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["ID", "domicilio", "face"],
        "big": "Nivel 2",
        "big_label": "documento, domicilio y rostro",
        "kyc_note": "Pueden pedir la verificación en cualquier momento. Disparador fijo (Terms §21.1.5, 25 NOV 2026): al llegar a 2.200 USD depositados en total o superarlos.",
    },
    "roobet": {
        "meta": [
            ("Operador", "crypto/offshore"),
            ("Revisión fila", "30 SEP 2026"),
            ("Licencia", "Curaçao · según su home"),
        ],
        "seals": [
            ("Licencia", ["Curaçao · según su home", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["Fila 30 SEP 2026", "rechequeo 31 OCT 2026"]),
        ],
        "facts": [
            ("Welcome", "+10%", "instant RB · 24 h"),
            ("Ritmo", "30 min", "reclamo · sin vencimiento"),
            ("Retiro", "Sin dato publicado", "sin plazo publicado"),
            ("KYC", "Nivel 2", "pasaporte, licencia o documento"),
        ],
        "bonus_sub": "Instant rakeback y un boost de 24 h. No es un match. No hay un Nx publicado.",
        "paths": [
            {
                "lab": "Chip de la fila",
                "big": "RB",
                "title": "Instant rakeback",
                "items": [
                    "Un porcentaje de lo apostado",
                    "Reclamable cada 30 minutos",
                    "Sin vencimiento",
                    "No es un match de depósito",
                ],
            },
            {
                "lab": "Boost",
                "big": "+10%",
                "title": "24 h al registrarse",
                "items": [
                    "Sobre el instant rakeback",
                    "No es un match",
                    "Sin Nx publicado",
                    "Heat Check no es el chip",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "No es un match de depósito. El artículo no publica un Nx. Heat Check es una señal de free bets y no reemplaza el chip.",
        "rows": [
            (
                "Tipos",
                "Sportsbook listado en su home · 31 OCT 2026",
                "Catálogo: hueco",
            ),
            (
                "Vistos",
                "Sin señal de lobby en el archivo",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 03 OCT 2026",
                "Sin pozo observado",
            ),
        ],
        "side": [
            ("+10%", "Boost 24 h", "Sobre el instant rakeback"),
            ("30 min", "Reclamo", "Sin vencimiento"),
        ],
        "stages": [
            ("Depósito", "Crypto + fiat", "Swapped · AR: transferencia con DNI"),
            ("KYC", "Nivel 2", "pasaporte, licencia o documento"),
            ("Retiro", "Sin dato publicado", "la ficha no publica un plazo"),
            ("Proceso", "Sin plazo publicado", "sin horas en esta ficha"),
        ],
        "caveat_strong": "Moneda local ≠ licencia local.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["pasaporte", "licencia", "documento de gobierno"],
        "big": "Nivel 2",
        "big_label": "pasaporte, licencia o documento",
        "kyc_note": "Cuándo lo exigen: no verificado · 03 OCT 2026.",
    },
    "duelbits": {
        "meta": [
            ("Operador", "casino cripto"),
            ("Revisión", "24 OCT 2026"),
            ("Licencia", "Curaçao (CGA)"),
        ],
        "seals": [
            ("Licencia", ["CGA · OGL/2024/1507/0838", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["24 OCT 2026", "sin nota · +18"]),
        ],
        "facts": [
            ("Licencia", "CGA", "OGL/2024/1507/0838"),
            ("Retiros", "crypto", "sin fiat MX/AR"),
            ("Antes de retirar", "10%", "del depósito · según la ayuda (§5.3)"),
            ("KYC", "2.000", "EUR aprox · depósitos o retiros"),
        ],
        "bonus_sub": "No hay un chip de bono adoptado. Las cifras de rakeback de la ayuda no cuadran.",
        "paths": [
            {
                "lab": "Ayuda · Fast Facts",
                "big": "5%",
                "title": "Rakeback, una versión",
                "items": [
                    "5% por ventana, según la ayuda",
                    "Instantáneo, diario, semanal y mensual",
                    "No cuadra con el máximo del 25%",
                    "No es el dato principal",
                ],
            },
            {
                "lab": "Ayuda · misma página",
                "big": "25%",
                "title": "Tope recurrente",
                "items": [
                    "Máximo recurrente del 25%",
                    "No cuadra con el máximo del 25%",
                    "No elegimos una cifra",
                    "Ace's Lounge es el VIP. No es el dato principal.",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "No publicamos un multiplicador de bono. El bono de bienvenida en giros viene de una fuente de terceros y no es el dato principal.",
        "rows": [
            (
                "Tipos",
                "Sportsbook: declarado en la ayuda (Fast Facts) · 24 OCT 2026",
                "Catálogo: hueco · 24 OCT 2026",
            ),
            (
                "Vistos",
                "Sin señal de este operador en el archivo",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 24 OCT 2026",
                "Sin pozo observado",
            ),
        ],
        "side": [
            ("10%", "Del depósito", "Antes de retirar · según la ayuda (§5.3)"),
            ("crypto", "Retiros", "Sin método fiat"),
        ],
        "stages": [
            ("Depósito", "Crypto", "fiat solo vía tercero · sin MX/AR"),
            ("KYC", "2.000 EUR", "aprox · o en cualquier momento"),
            ("Retiro", "Solo crypto", "mínimo según la moneda (ayuda)"),
            ("Proceso", "Minutos, según la ayuda", "sujeto a revisiones · revisa el estado antes"),
        ],
        "caveat_strong": "Revisa el estado de los retiros antes de depositar.",
        "caveat": "Los retiros son solo en cripto. No hay un método fiat de México ni de Argentina en la lista.",
        "chain": ["controles reforzados", "en cualquier momento"],
        "big": "2.000",
        "big_label": "EUR acumulados, cifra aproximada",
        "kyc_note": "Pueden pedir la verificación en cualquier momento. Centro de ayuda, artículo 16335255 · 24 OCT 2026.",
    },
    "goated": {
        "meta": [
            ("Operador", "casino cripto"),
            ("Revisión", "23 dic 2026"),
            ("Licencia", "Anjouan"),
        ],
        "seals": [
            ("Licencia", ["Anjouan · ALSI-202411063-FI2", "Una licencia offshore no es una licencia local de tu país."]),
            ("Revisión", ["23 dic 2026", "sin nota · +18"]),
        ],
        "facts": [
            ("Licencia", "Anjouan", "ALSI-202411063-FI2"),
            ("KYC", "Nivel 1", "antes del primer depósito"),
            ("Antes de retirar", "1x", "cada depósito · ayuda de coin mixing"),
            ("Bono", "x35", "depósito + bono · primer depósito"),
        ],
        "bonus_sub": "El chip es el bono de primer depósito. El rakeback no tiene tasa base publicada.",
        "paths": [
            {
                "lab": "Ayuda · 6 dic 2026",
                "big": "x35",
                "title": "Primer depósito",
                "items": [
                    "100% hasta $1.000 USD",
                    "Mínimo $20",
                    "Pedirlo a soporte antes de apostar",
                    "Apuesta máxima $10 en el rollover",
                ],
            },
            {
                "lab": "Ayuda · rakeback",
                "big": "Bronze 1",
                "title": "Rakeback, sin tasa base",
                "items": [
                    "Empieza en Bronze 1",
                    "Tasa base no declarada en la ayuda",
                    "Boosts +15% / +20% / +10%",
                    "No es el dato principal del chip",
                ],
            },
        ],
        "hinge_n": "Qué no es",
        "hinge": "El 100% hasta $1.000 no es rakeback. La tasa base de rakeback no está declarada en la ayuda de Goated (leída el 23 dic 2026).",
        "rows": [
            (
                "Tipos",
                "Sportsbook: el sitio lista Sports · 23 dic 2026",
                "Catálogo: originales, slots y casino en vivo, según el sitio",
            ),
            (
                "Vistos",
                "Dana Race del 23 dic 2026 en Actualidad",
                "No hay ranking de más jugados",
            ),
            (
                "Jackpot",
                "Historial de jackpots progresivos: hueco · 23 dic 2026",
                "Sin pozo en esta ficha",
            ),
        ],
        "side": [
            ("1x", "Del depósito", "Antes de retirar · ayuda de coin mixing"),
            ("crypto", "Retiros", "2FA obligatorio · comisión de red aparte"),
        ],
        "stages": [
            ("Depósito", "Crypto", "tarjeta vía Onramper · sin método local declarado"),
            ("KYC", "Nivel 1", "antes de depositar, retirar o usar vault"),
            ("Retiro", "Crypto", "2FA · comisión de red aparte"),
            ("Proceso", "Minutos, según la ayuda", "los montos mayores pasan a revisión · umbral no declarado"),
        ],
        "caveat_strong": "Completa el Nivel 1 antes de depositar.",
        "caveat": "Hay que apostar 1x cada depósito antes de retirar. El umbral de revisión manual no está declarado en la ayuda de Goated (leída el 23 dic 2026).",
        "chain": ["Nivel 1", "Nivel 2 o 3 si lo piden"],
        "big": "Nivel 1",
        "big_label": "antes del primer depósito",
        "kyc_note": "Nombre legal, fecha de nacimiento y dirección. Ayuda de verificación, leída el 23 dic 2026.",
    },
}


def hero_art() -> str:
    return f'<div class="hero-art" aria-hidden="true">\n      {HERO_SVG}\n    </div>'


def index_ops_html() -> str:
    bits = []
    for slug, name, chip, chip_s, blurb in INDEX_LINES:
        bits.append(
            "<a class=\"op-line\" href=\"/casinos/"
            + e(slug)
            + "/\"><span class=\"who\"><span class=\"lab\">En Casinos</span><span class=\"name\">"
            + e(name)
            + "</span></span><span class=\"n\">"
            + e(chip)
            + "</span><span class=\"s\"><span class=\"chip-s\">"
            + e(chip_s)
            + "</span>"
            + e(blurb)
            + "</span></a>"
        )
    return "\n".join(bits)


def meta_html(pairs: list[tuple[str, str]]) -> str:
    bits = []
    for i, (lab, val) in enumerate(pairs):
        if i:
            bits.append(" · ")
        bits.append(f"<b>{e(lab)}</b> {e(val)}")
    return f'<p class="meta">{"".join(bits)}</p>'


def seals_html(seals: list[tuple[str, list[str]]]) -> str:
    bits = []
    for title, lines in seals:
        body = "<br>".join(e(line) for line in lines)
        bits.append(
            f'<div class="seal"><span class="ring" aria-hidden="true"></span><span><b>{e(title)}</b>{body}</span></div>'
        )
    return f'<div class="seals">{"".join(bits)}</div>'


def fact_icon(index: int) -> str:
    """Four distinct 1.7px copper marks for the hero fact card, in row order."""
    paths = (
        '<rect x="4" y="10" width="16" height="10" rx="1.5"/><path d="M4 10h16M12 10v10M12 10c-2.2-3.2-5.2-3.2-5.2-1.2S9.4 10 12 10c2.2-3.2 5.2-3.2 5.2-1.2S14.6 10 12 10"/>',
        '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.2"/><path d="M12 4v3.2M12 16.8V20M4 12h3.2M16.8 12H20M6.4 6.4l2.2 2.2M15.4 15.4l2.2 2.2M17.6 6.4l-2.2 2.2M8.6 15.4l-2.2 2.2"/>',
        '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l2.5 1.5"/><path d="M16.5 7.5 18 6"/>',
        '<rect x="3.5" y="6" width="17" height="12" rx="1.6"/><circle cx="9" cy="12" r="2"/><path d="M13.2 10.4h4.2M13.2 13.6h3.2"/>',
    )
    inner = paths[index % len(paths)]
    return (
        '<svg class="fact-ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" '
        'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        f"{inner}</svg>"
    )


def facts_html(facts: list[tuple[str, str, str]]) -> str:
    cells = []
    for index, (k, n, s) in enumerate(facts):
        cells.append(
            f'<div class="fact">{fact_icon(index)}<div class="k">{e(k)}</div>'
            f'<div class="n big">{e(n)}</div><div class="s sm">{e(s)}</div></div>'
        )
    return f'<div class="card facts">{"".join(cells)}</div>'


def boost_row_html(row: dict | None) -> str:
    if not row:
        return ""
    fuente = (
        f'<br><em>Fuente · <a href="{e(row["href"])}" target="_blank" rel="noopener">{e(row["source"])}</a></em>'
    )
    return (
        f'<div class="rows"><div class="row"><div class="lab">{e(row["lab"])}</div>'
        f'<div class="val">{e(row["val"])}{fuente}</div></div></div>'
    )


def paths_html(paths: list[dict]) -> str:
    blocks = []
    for path in paths:
        items = "".join(f"<li>{e(item)}</li>" for item in path["items"])
        big = e(path["big"])
        note = path.get("big_note")
        if note:
            big += f'<span class="big-note">{e(note)}</span>'
        blocks.append(
            f'<div class="path"><p class="lab">{e(path["lab"])}</p><p class="big">{big}</p><p class="title">{e(path["title"])}</p><ul>{items}</ul></div>'
        )
    return f'<div class="paths">{"".join(blocks)}</div>'


def paths_caveat_html(caveat: dict | None) -> str:
    if not caveat:
        return ""
    return (
        '\n          <p class="caveat"><strong>'
        f'{e(caveat["strong"])}</strong> {e(caveat["body"])}</p>'
    )


def juice_html(rows: list[tuple[str, str, str]], side: list[tuple[str, str, str]]) -> str:
    row_html = []
    for lab, val, em in rows:
        em_html = f"<br><em>{e(em)}</em>" if em else ""
        row_html.append(
            f'<div class="row"><div class="lab">{e(lab)}</div><div class="val">{e(val)}{em_html}</div></div>'
        )
    stats = []
    for n, lab, paragraph in side:
        stats.append(
            f'<div class="stat"><div class="n">{e(n)}</div><div class="l">{e(lab)}</div><p>{e(paragraph)}</p></div>'
        )
    return (
        f'<div class="asym"><div><div class="rows">{"".join(row_html)}</div>'
        f'<p class="gap">{e(GAP)}</p></div><aside class="side">{"".join(stats)}</aside></div>'
    )


def flow_html(stages: list[tuple[str, str, str]]) -> str:
    bits = []
    for label, big, fine in stages:
        bits.append(
            f'<div class="stage"><div class="dot"></div><div class="t">{e(label)}</div><div class="b">{e(big)}</div><div class="f">{e(fine)}</div></div>'
        )
    return f'<div class="flow">{"".join(bits)}</div>'


def chain_html(parts: list[str]) -> str:
    bits = []
    for i, part in enumerate(parts):
        if i:
            bits.append(' <span>→</span> ')
        bits.append(e(part))
    return f'<p class="chain">{"".join(bits)}</p>'


_FEED: dict[str, dict] | None = None
_NOW = datetime.now(timezone.utc)


def feed_row(senal_id: str) -> dict:
    """The /actualidad/ feed row for a timeline item. Every mesa señal must exist there."""
    global _FEED
    if _FEED is None:
        _FEED = {row["id"]: row for row in render_senales.load_feed()}
    row = _FEED.get(senal_id)
    if row is None:
        raise SystemExit(f"mesa señal {senal_id} is not in content/senales.json")
    return row


def timeline_expired(senal_id: str) -> bool:
    """Same rule as /actualidad/: expired:true, or ends_at (UTC) at or before the render clock."""
    return render_senales.is_expired(feed_row(senal_id), _NOW)


def timeline_badge(senal_id: str) -> str:
    """Same EXPIRADA · Vencida DD MON markup as the /actualidad/ archive."""
    row = dict(feed_row(senal_id), _expired=True)
    return render_senales.expiry_html(row)


def timeline_html(items: list[dict]) -> str:
    if not items:
        return '<p class="sub">No hay actualidad de este operador en el archivo. No es un hub por operador.</p>'
    lis = []
    for item in items:
        expired = timeline_expired(item["id"])
        cls = ' class="is-expired"' if expired else ""
        badge = timeline_badge(item["id"]) if expired else ""
        lis.append(
            f'<li{cls}><time datetime="{e(item["date"])}">{e(item["when"])}</time>'
            f'<div>{badge}<div class="ev"><a href="/actualidad/#{e(item["id"])}">{e(item["title"])}</a></div>'
            f'<div class="d">{e(item["line"])}</div></div></li>'
        )
    return (
        '<p class="sub">Salen del archivo de Actualidad. No es un hub por operador.</p>'
        f'<ul class="tl">{"".join(lis)}</ul>'
    )


def annex_html(data: dict) -> str:
    parts = []
    note = data.get("licencia_note_html", "")
    for dt, dd in data["sheet"]:
        body, has_warn = peel_warn(dd)
        parts.append(f"<p><b>{e(dt)}.</b> {e(body)}</p>")
        if has_warn:
            parts.append(warn_html())
        if note and dt == "Licencia":
            parts.append(note)
    return f"""<details>
          <summary>Anexo · empresa / licencia (dossier, no el gancho)</summary>
          <div class="body">
            {"".join(parts)}
            {fuentes_html(data["fuentes"], data.get("fuentes_plain", ""))}
          </div>
        </details>"""


def reviewed_html(data: dict) -> str:
    iso = data.get("reviewed")
    if not iso:
        return ""
    return (
        f'<p class="fecha" data-reviewed><time datetime="{e(iso)}">'
        f"Revisado el {fecha_corta_es(iso)}</time></p>"
    )


def fecha_corta_es(iso: str) -> str:
    year, month, day = iso.split("-")
    corto = ("", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
    return f"{int(day)} {corto[int(month)]} {year}"


def lede_html(paragraphs: list[str]) -> str:
    bits = []
    for i, paragraph in enumerate(paragraphs):
        cls = "lede" if i == 0 else "lede lede-next"
        bits.append(f'<p class="{cls}">{e(paragraph)}</p>')
    return "".join(bits)


def plata_money_html(data: dict) -> str:
    """Keep the published money block: Brazil warning as a link, retirar notes in the same prose."""
    bits = []
    for paragraph in data["plata"]:
        body, has_warn = peel_warn(paragraph)
        bits.append(f"<p>{e(body)}</p>")
        if has_warn:
            bits.append(warn_html())
    retiro = data.get("retiro_html") or ""
    if 'class="prose retiro"' in retiro:
        return f'<div class="prose">{"".join(bits)}</div>{retiro}'
    inner = retiro.replace('<div class="prose">', "").replace("</div>", "")
    return f'<div class="prose">{"".join(bits)}{inner}</div>'


def prose_html(paragraphs: list[str]) -> str:
    bits = []
    for paragraph in paragraphs:
        body, has_warn = peel_warn(paragraph)
        bits.append(f"<p>{e(body)}</p>")
        if has_warn:
            bits.append(warn_html())
    return f'<div class="prose">{"".join(bits)}</div>'


def kyc_prose(data: dict) -> str:
    extra = data.get("kyc_html") or ""
    parts = [f"<p>{e(data['kyc'])}{extra}</p>"]
    parts.extend(f"<p>{e(p)}</p>" for p in data.get("riesgo", []))
    extra = data.get("riesgo_html")
    if extra:
        parts.append(extra)
    return f'<div class="prose">{"".join(parts)}</div>'


def raw_section(data: dict, key: str) -> str:
    """Optional raw HTML for one ficha. Other fichas omit the key and stay unchanged."""
    raw = data.get(key) or ""
    if not raw.strip():
        return ""
    return raw.rstrip() + "\n        "


def fold_html(fold_id: str, summary_html: str, body: str) -> str:
    ident = f' id="{fold_id}"' if fold_id else ""
    return (
        f'<details class="fold"{ident}>\n'
        f"          <summary>{summary_html}</summary>\n"
        f'          <div class="fold-body">\n'
        f"{body}\n"
        f"          </div>\n"
        f"        </details>"
    )


def mexico_section(raw: str) -> str:
    """Fold the long México list. The licence line and the local-law line stay open."""
    if not raw.strip():
        return ""
    h2 = re.search(r'<h2 id="mexico">.*?</h2>', raw)
    intro = re.search(r"<p>México es un mercado.*?</p>", raw)
    bullets = re.search(r"<ul>.*?</ul>", raw, re.S)
    licence = re.search(r"<p>Una licencia offshore no es una licencia local de tu país\.</p>", raw)
    local = re.search(r"<p>Revisar la ley local es responsabilidad tuya\. \+18\.</p>", raw)
    if not all((h2, intro, bullets, licence, local)):
        raise SystemExit("cloudbet México section no longer matches the fold split")
    folded = fold_html(
        "mexico-detalle",
        "<h3>Qué dicen las páginas de Cloudbet</h3>",
        f"            {intro.group(0)}\n            {bullets.group(0)}",
    )
    return (
        '<section class="block" aria-labelledby="mexico">\n'
        f"          {h2.group(0)}\n"
        f"          {folded}\n"
        '          <div class="prose">\n'
        f"            {licence.group(0)}\n"
        f"            {local.group(0)}\n"
        "          </div>\n"
        "        </section>\n        "
    )


def signals_section(data: dict) -> str:
    """Fold the signal list. The licence quote stays outside the fold."""
    quote = f'<blockquote class="quote">{e(data["offshore"])}</blockquote>'
    items = data["senales"]
    if not items:
        return (
            '<section class="sig" aria-labelledby="senales">\n'
            '          <h2 id="senales">Actualidad observada</h2>\n'
            '          <div class="sig-grid">\n'
            f"            <div>{timeline_html(items)}</div>\n"
            f"            {quote}\n"
            "          </div>\n"
            "        </section>"
        )
    html_bits = timeline_html(items)
    sub, ul = html_bits.split("</p>", 1)
    sub = sub + "</p>"
    folded = fold_html("senales-lista", "<h3>Actualidad del archivo</h3>", ul)
    return (
        '<section class="sig" aria-labelledby="senales">\n'
        '          <h2 id="senales">Actualidad observada</h2>\n'
        '          <div class="sig-grid">\n'
        "            <div>\n"
        f"              {sub}\n"
        f"              {folded}\n"
        "            </div>\n"
        f"            {quote}\n"
        "          </div>\n"
        "        </section>"
    )


def ficha_nav(data: dict) -> tuple[str, str]:
    items = [
        ("importa", "Lo que importa de este casino", "Importa"),
        ("bono", "Bono real vs marketing", "Bono"),
        ("juegos", "Juegos y jackpots", "Juegos"),
        ("plata", data["plata_title"], "Dinero"),
    ]
    if (data.get("mexico_html") or "").strip():
        items.append(("mexico", "México: qué dicen las páginas de Cloudbet", "México"))
    items.extend(
        [
            ("riesgo", "Condiciones y riesgo", "Riesgo"),
            ("senales", "Actualidad observada", "Actualidad"),
            ("faq", "Preguntas", "Preguntas"),
            ("comparacion-title", "Comparación declarada", "Comparación"),
            ("otros", "Otros casinos", "Otros"),
        ]
    )
    toc_lis = "\n".join(
        f'          <li><a href="#{anchor}">{e(label)}</a></li>' for anchor, label, _chip in items
    )
    toc = (
        '<aside class="toc" aria-label="En esta página">\n'
        "        <p>En esta página</p>\n"
        "        <ol>\n"
        f"{toc_lis}\n"
        "        </ol>\n"
        "      </aside>"
    )
    chips = '<nav class="chips jump" aria-label="En esta página">' + "".join(
        f'<a href="#{anchor}">{e(chip)}</a>' for anchor, _label, chip in items
    ) + "</nav>"
    return toc, chips



def rewrite_nav(data: dict) -> tuple[str, str]:
    items = data["nav"]
    toc_lis = "\n".join(
        f'          <li><a href="#{anchor}">{e(label)}</a></li>' for anchor, label, _chip in items
    )
    toc = (
        '<aside class="toc" aria-label="En esta página">\n'
        "        <p>En esta página</p>\n"
        "        <ol>\n"
        f"{toc_lis}\n"
        "        </ol>\n"
        "      </aside>"
    )
    chips = '<nav class="chips jump" aria-label="En esta página">' + "".join(
        f'<a href="#{anchor}">{e(chip)}</a>' for anchor, _label, chip in items
    ) + "</nav>"
    return toc, chips


def render_rewrite_ficha(slug: str) -> str:
    data = FICHAS[slug]
    path = f"/casinos/{slug}/"
    url = f"{HOST}{path}"
    title = data["title"]
    description = data["description"]
    faqs = data["faqs"]
    graph = [
        org(),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": "es",
            "isPartOf": {"@type": "WebSite", "@id": f"{HOST}/#website", "name": "Planeta Ruleta", "url": f"{HOST}/"},
            "about": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "mainEntity": {"@id": f"{url}#article"},
            "dateModified": data["modified"],
        },
        {
            "@type": "Article",
            "@id": f"{url}#article",
            "headline": data["h1"],
            "description": description,
            "inLanguage": "es",
            "datePublished": data.get("published", "2026-10-03"),
            "dateModified": data["modified"],
            "image": OG_IMAGE,
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": {"@id": f"{url}#webpage"},
        },
        breadcrumb_ld(
            url,
            [("Inicio", f"{HOST}/"), ("Casinos", f"{HOST}/casinos/"), (data["name"], url)],
        ),
        faq_ld(url, faqs),
    ]
    toc, chips = rewrite_nav(data)
    body = f'''
      <div class="layout layout-wide">
      {toc}
      <div class="af-main">
      {crumbs_html([("Inicio", "/"), ("Casinos", "/casinos/"), (data["name"], None)])}
      <article class="ficha ficha-rewrite">
        <header class="hero">
          <div>
            <p class="eyebrow">Ficha de casino · +18</p>
            <h1>{e(data.get("h1_visible") or data["h1"])}</h1>
            {lede_html(data["lede"])}
          </div>
          {facts_html(VISUAL[slug]["facts"])}
          <div class="hero-notes">
            {data.get("open_html") or ""}
          </div>
        </header>
        {chips}
        {data["sections_html"]}
        <section class="block faq-canal" id="faq" aria-labelledby="faq-title">
          <div>
            <h2 id="faq-title">Preguntas</h2>
            {faq_html(faqs)}
          </div>
          <div class="ficha-tg">{canal_cta_html("mesa-canal")}</div>
        </section>
      </article>
      <section class="cmp-sec" aria-labelledby="comparacion-title">
        {fold_html("comparacion", '<h2 id="comparacion-title">Comparación declarada</h2>', '''        <p class="cmp-note">La misma tabla que en <a href="/casinos/#comparacion">la comparación de las fichas</a>. Sin insignia de ganador.</p>
''' + compare_table(slug))}
      </section>
      <section class="block" aria-labelledby="otros">
        {fold_html("", '<h2 id="otros">Otros casinos</h2>', otros_html(slug) + '''
        <p class="after"><a href="/casinos/">Todas las fichas</a> · <a href="/#mesa">Tira corta en la home</a></p>''')}
      </section>
      <div class="aff-foot">{affiliate_html()}</div>
      </div>
      </div>
'''
    modified = data["modified"]
    if data.get("dateline"):
        raw = data["dateline"]
        dateline = raw if raw.startswith("<span>") else f"<span>{e(raw)}</span>"
    else:
        dateline = f'<span>Fecha de la ficha, <time datetime="{modified}">{fecha_larga(modified)}</time></span>'
    return page(title, description, path, graph, body, with_toc=True, dateline=dateline)


def render_layout_page(slug: str) -> str:
    data = FICHAS[slug]
    path = f"/casinos/{slug}/"
    url = f"{HOST}{path}"
    title = data["title"]
    description = data["description"]
    faqs = casino_layout.LAYOUTS[slug]["faqs"]
    graph = [
        org(),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": "es",
            "isPartOf": {"@type": "WebSite", "@id": f"{HOST}/#website", "name": "Planeta Ruleta", "url": f"{HOST}/"},
            "about": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "mainEntity": {"@id": f"{url}#article"},
            "dateModified": data["modified"],
        },
        {
            "@type": "Article",
            "@id": f"{url}#article",
            "headline": data["h1"],
            "description": description,
            "inLanguage": "es",
            "datePublished": data.get("published", "2026-10-03"),
            "dateModified": data["modified"],
            "image": OG_IMAGE,
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": {"@id": f"{url}#webpage"},
        },
        breadcrumb_ld(
            url,
            [("Inicio", f"{HOST}/"), ("Casinos", f"{HOST}/casinos/"), (data["name"], url)],
        ),
        faq_ld(url, faqs),
    ]
    body = casino_layout.render_body(slug, data["name"], canal_cta_html("mesa-canal"))
    updated = casino_layout.UPDATED[slug]
    reviewed_attr = ' class="fecha" data-reviewed' if slug == "goated" else ""
    dateline = (
        f'<span{reviewed_attr}>Actualizado el <time datetime="{updated}">{fecha_larga(updated)}</time></span>'
    )
    return page(
        title,
        description,
        path,
        graph,
        body,
        dateline=dateline,
        bare=True,
        body_class="c-page",
    )


def render_ficha(slug: str) -> str:
    return render_layout_page(slug)
    data = FICHAS[slug]
    if data.get("rewrite"):
        return render_rewrite_ficha(slug)
    path = f"/casinos/{slug}/"
    url = f"{HOST}{path}"
    title = data["title"]
    description = data["description"]
    faqs = data["faqs"]
    graph = [
        org(),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": "es",
            "isPartOf": {"@type": "WebSite", "@id": f"{HOST}/#website", "name": "Planeta Ruleta", "url": f"{HOST}/"},
            "about": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "mainEntity": {"@id": f"{url}#article"},
            "dateModified": data["modified"],
        },
        {
            "@type": "Article",
            "@id": f"{url}#article",
            "headline": data["h1"],
            "description": description,
            "inLanguage": "es",
            "datePublished": data.get("published", "2026-10-03"),
            "dateModified": data["modified"],
            "image": OG_IMAGE,
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": {"@id": f"{url}#webpage"},
        },
        breadcrumb_ld(
            url,
            [("Inicio", f"{HOST}/"), ("Casinos", f"{HOST}/casinos/"), (data["name"], url)],
        ),
        faq_ld(url, faqs),
    ]
    visual = VISUAL[slug]
    toc, chips = ficha_nav(data)
    body = f"""
      <div class="layout layout-wide">
      {toc}
      <div class="af-main">
      {crumbs_html([("Inicio", "/"), ("Casinos", "/casinos/"), (data["name"], None)])}
      <article class="ficha">
        <header class="hero hub-split">
          <div>
            <p class="eyebrow">Ficha de casino · +18</p>
            <h1>{e(data.get("h1_visible") or data["name"])}</h1>
            {lede_html(data["lede"])}
            {reviewed_html(data)}
          </div>
          <aside class="hub-side">
<h2 id="importa">Lo que importa de este casino</h2>
{facts_html(visual["facts"])}
{meta_html(visual["meta"])}
            {seals_html(visual["seals"])}
          </aside>
        </header>
        {chips}
        <section class="bonus" aria-labelledby="bono">
          <h2 id="bono">Bono real vs marketing</h2>
          <p class="sub">{e(visual["bonus_sub"])}</p>
          {paths_html(visual["paths"])}{paths_caveat_html(visual.get("paths_caveat"))}
          {boost_row_html(visual.get("boost_row"))}
          <div class="hinge"><div class="n">{e(visual["hinge_n"])}</div><p>{e(visual["hinge"])}</p></div>
          {prose_html(data["bono"])}
          <div class="prose">{GUIDE_LINKS}</div>
        </section>
        <section class="juice" aria-labelledby="juegos">
          <h2 id="juegos">Juegos y jackpots</h2>
          {juice_html(visual["rows"], visual["side"])}{data.get("juegos_guide_html", "")}
        </section>
        <section class="money" aria-labelledby="plata">
          <h2 id="plata">{e(data["plata_title"])}</h2>
          {flow_html(visual["stages"])}
          <p class="caveat"><strong>{e(visual["caveat_strong"])}</strong> {e(visual["caveat"])}</p>
          {plata_money_html(data)}
        </section>
        {mexico_section(data.get("mexico_html") or "")}<section class="kyc" aria-labelledby="riesgo">
          <div class="kyc-grid">
            <div>
              <h2 id="riesgo">Condiciones y riesgo</h2>
              {chain_html(visual["chain"])}
              <p class="note">{e(visual["kyc_note"])}</p>
            </div>
            <div>
              <p class="big72">{e(visual["big"])}</p>
              <p>{e(visual["big_label"])}</p>
            </div>
          </div>
          {kyc_prose(data)}{data.get("kyc_guide_html", "")}
        </section>
        {signals_section(data)}
        <section class="foot-doc">
          {annex_html(data)}
          {affiliate_html()}
        </section>
        {data.get("after_faq_html", "")}
        <section class="block faq-canal" id="faq" aria-labelledby="faq-title">
          <div>
            <h2 id="faq-title">Preguntas</h2>
            {faq_html(faqs)}
          </div>
          <div class="ficha-tg">{canal_cta_html("mesa-canal")}</div>
        </section>
      </article>
      <section class="cmp-sec" aria-labelledby="comparacion-title">
        {fold_html("comparacion", '<h2 id="comparacion-title">Comparación declarada</h2>', '''        <p class="cmp-note">La misma tabla que en <a href="/casinos/#comparacion">la comparación de las fichas</a>. Sin insignia de ganador.</p>
''' + compare_table(slug))}
      </section>
      <section class="block" aria-labelledby="otros">
        {fold_html("", '<h2 id="otros">Otros casinos</h2>', otros_html(slug) + '''
        <p class="after"><a href="/casinos/">Todas las fichas</a> · <a href="/#mesa">Tira corta en la home</a></p>''')}
      </section>
      </div>
      </div>
"""
    modified = data["modified"]
    dateline = f'<span>Fecha de la ficha, <time datetime="{modified}">{fecha_larga(modified)}</time></span>'
    return page(title, description, path, graph, body, with_toc=True, dateline=dateline)


class _OpenCopy(HTMLParser):
    """Count needles that occur outside every <details>."""

    def __init__(self, needles: tuple[str, ...]) -> None:
        super().__init__(convert_charrefs=True)
        self.needles = needles
        self.depth = 0
        self.open_hits = {needle: 0 for needle in needles}

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "details" and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            return
        for needle in self.needles:
            self.open_hits[needle] += data.count(needle)


def assert_open_compliance(text: str, slug: str, data: dict) -> None:
    needles = [
        "Una licencia offshore no es una licencia local de tu país.",
        "+18",
        "No somos un casino",
        "no es un enlace de afiliado y no abre un depósito.",
    ]
    if slug in {"cloudbet", "goated", "rainbet", "roobet"}:
        needles.append("Revisar la ley local es responsabilidad tuya. +18.")
    parser = _OpenCopy(tuple(needles))
    parser.feed(text)
    missing = [needle for needle, count in parser.open_hits.items() if count < 1]
    if missing:
        raise SystemExit(f"{slug} has no open copy of: {missing}")


def build_files() -> dict:
    files = {}
    for slug in FICHAS:
        path = ROOT / "casinos" / slug / "index.html"
        files[path] = render_ficha(slug)
        assert_open_compliance(files[path], slug, FICHAS[slug])
    banned = (
        "mejor casino",
        "vpn",
        "AggregateRating",
        "noindex",
        '"@type": "Review"',
        '"@type": "Product"',
        "candidato",
        "ola 1",
    )
    for path, text in files.items():
        low = text.lower()
        for word in banned:
            if word.lower() in low:
                raise SystemExit(f"banned phrase {word!r} in {path}")
        if "Enlace de afiliado no activo." in text:
            raise SystemExit(f"inactive affiliate notice must stay off {path}")
        if 'data-site-cta-tg' not in text or 'data-cta-location="mesa-canal"' not in text:
            raise SystemExit(f"missing soft canal CTA in {path}")
        if "href=\"" + SITE_CTA_TG_URL + "\"" not in text:
            raise SystemExit(f"canal CTA is not the public-channel fallback in {path}")
        if "/mesa/" in text or 'content="#0B1520"' in text:
            raise SystemExit(f"stale mesa path or non-v5 theme in {path}")
        if "pr-chrome:nav" not in text or "pr-chrome:footer" not in text:
            raise SystemExit(f"missing shared chrome markers in {path}")
        if 'content="#D5E9DE"' not in text or "/css/v5.css" not in text:
            raise SystemExit(f"missing v5 chrome in {path}")
    return files


def main(argv: list[str] | None = None) -> None:
    check = "--check" in (argv if argv is not None else sys.argv[1:])
    files = build_files()
    if check:
        drift = 0
        nav = render_chrome.load_nav()
        index_path = ROOT / "casinos" / "index.html"
        files_for_check = dict(files)
        files_for_check[index_path] = index_path.read_text(encoding="utf-8")
        newest = newest_casinos_date()
        published_index = files_for_check[index_path]
        if f'datetime="{newest}"' not in published_index:
            print(f"casinos/index.html: Actualizado el date is not {newest}")
            drift += 1
        for path, text in files_for_check.items():
            rel = path.relative_to(ROOT)
            url_path = "/" + str(rel.parent).replace("\\", "/") + "/"
            if url_path == "/casinos/index.html/":
                url_path = "/casinos/"
            if path.name == "index.html" and path.parent == ROOT / "casinos":
                url_path = "/casinos/"
            elif path.parent.parent == ROOT / "casinos":
                url_path = f"/casinos/{path.parent.name}/"
            if not path.is_file():
                print(f"missing {rel}")
                drift += 1
                continue
            published = path.read_text(encoding="utf-8")
            problems = []
            if "/mesa/" in published or 'content="#0B1520"' in published:
                problems.append("published page still has a /mesa/ path or the old theme-color")
            if render_chrome.render_nav(url_path, nav) not in published:
                problems.append("published nav chrome drift")
            if render_chrome.render_footer(url_path, nav) not in published:
                problems.append("published footer chrome drift")
            if 'content="#D5E9DE"' not in published or "/css/v5.css" not in published:
                problems.append("published page is missing v5 chrome")
            if f'rel="canonical" href="{HOST}{url_path}"' not in published:
                problems.append("published canonical is not the /casinos/ URL")
            # The generator must keep emitting the same v5 chrome contract.
            if render_chrome.render_nav(url_path, nav) not in text:
                problems.append("generator nav chrome drift")
            if problems:
                print(f"{rel}: {', '.join(problems)}")
                drift += 1
        if drift:
            raise SystemExit(f"{drift} casino pages failed --check")
        print(f"{len(files)} casino pages keep v5 chrome and /casinos/ paths")
        return
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()

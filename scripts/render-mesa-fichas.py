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
            "Welcome: x40 sobre depósito+bono, o camino sin ese rollover. Race, torneo y RakeBoosts son señales, no este chip. (ver aviso: la ayuda muestra un solo camino)",
            "Rakeback 5% del house edge (Bronze), cash, casino. Level Up es señal aparte (aprox). Bono de primer depósito: las bases no están publicadas.",
            "Rakeback 3.5% del house edge (welcome), vía código. No es un match con WR fijo.",
            "≤$2.5k/30d · 10% RB. Tal cual la celda. Sin WR en la celda.",
            "Instant RB · +10% welcome 24h. Tal cual la celda (30 SEP 2026). Sin WR en la celda.",
            "Rakeback: las cifras de la ayuda no cuadran (5% por ventana / máximo recurrente 25%). Bono de bienvenida en giros: fuente de terceros, no de primera mano · 24 OCT 2026. Sin requisito de apuesta en la celda.",
            "Bono de primer depósito: 100% hasta $1.000 USD, mínimo $20, rollover x35 sobre depósito + bono. Rakeback desde Bronze 1: la tasa base no está declarada en la ayuda de Goated (leída el 23 dic 2026).",
        ],
    ),
    (
        "Criptos / redes",
        [
            "FAQ 25 SEP 2026: BTC, ETH, LTC, XRP, SOL, TRX, BNB, USDT, USDC. Retiro AstroPay: AR, CL, CO, EC, MX, UY (ayuda 29 MAY 2026). Redes: no verificado · 03 OCT 2026.",
            "Clase: crypto · fiat/cards · ARS (Mercado Pago, NaranjaX, transferencia; ayuda 14 OCT 2026). Lista y redes: no verificado · 03 OCT 2026. USDT solo en el ejemplo de rakeback.",
            "Clase: crypto · fiat · Chile: Subtel ordenó bloquear stake.com (01 SEP 2026). Lista y redes: no verificado · 03 OCT 2026. BTC solo en el ejemplo de rakeback.",
            "Clase: crypto · buy card (Swapped) · la ayuda lista métodos locales solo para comprar cripto vía Swapped (tercero): SPEI MX, PSE CO, Khipu/Webpay CL; AR y PE no figuran en la tabla del artículo 103366. Lista y redes: en la ayuda de Cloudbet (23 nov 2026).",
            "Clase: crypto · fiat+Swapped · AR: transferencia con DNI (ayuda 18 JUN 2025) · fiat: 1% por depósito (T&C 9.7). Lista y redes: no verificado · 03 OCT 2026.",
            "Clase: crypto · compra fiat vía tercero (PIX BR, tarjetas). Sin método fiat MX/AR; MXN/ARS/CLP solo como moneda de referencia. Retiros solo crypto. Redes: no verificado · 24 OCT 2026. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
            "USDC en ETH/SOL/BSC, USDT en ETH/SOL/Tron/BSC, BTC, ETH, SOL, XRP con tag, TRX, LTC, BNB. Compra con tarjeta vía Onramper. Métodos de pago locales de LatAm: no declarado en la ayuda de Goated (leída el 23 dic 2026). Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
        ],
    ),
    (
        "KYC",
        [
            "ID + selfie + prueba de domicilio (Sumsub, nombrado en el AML). Terms §20: pueden restringir si el ID no se completa en 72 h; la verificación puede tardar hasta 7 días hábiles.",
            "ID de gobierno antes del primer retiro (Terms). Help: email → datos → ID → prueba de domicilio.",
            "Help 24 ago 2026: pasaporte, DNI ambos lados o licencia ambos lados. Cuándo lo exigen: no verificado · 25 SEP 2026.",
            "Niveles · L2 ID + prueba de domicilio + face (Sumsub). Disparador, texto de Cloudbet (Terms §21.1.5, 25 nov 2026): verificación al llegar a 2.200 USD depositados en total o superarlos.",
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
            "Registro de anjouangaming.com: Rain Group Ltd, ALSI-152406029-FI2, estado \"valid\", vencimiento 13 jun 2027; verificado el 10 nov 2026. Observación del registro, no confirmación de validez jurídica.",
            "Curaçao Gaming Authority, OGL/2024/1337/0628, Natural Nine B.V. (160998). /info/license dice \"Gaming Control Board\"; Terms y el certificado CGA dicen \"Gaming Authority\". Certificado Active.",
            "Curaçao-class por certificado CGA: OGL/2024/1451/0918, Active, otorgado 09/06/2025. Pie del sitio: Medium Rare N.V., sin número de licencia (31 OCT 2026).",
            "Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Help, 03 OCT 2026. Una licencia offshore no es una licencia local de tu país.",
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
            "25 SEP 2026 (fila). Señales: RakeBoosts 05 OCT, Daily Race 03 OCT y 26 SEP, torneo Gates 30 SEP 2026.",
            "28 SEP 2026 (rakeback). Level Up: 02 OCT 2026.",
            "25 SEP 2026",
            "23 NOV 2026 (bono, criptos, depósito y apuesta mínimos, retiros). KYC, métodos de pago y países: 04 NOV 2026. Licencia y sportsbook: 03 OCT 2026.",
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


def compare_table() -> str:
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
                cell_date = '<span class="cell-date">25 nov 2026</span>'
            elif name == "Cloudbet" and label in {"Criptos / redes", "KYC"}:
                cell_date = '<span class="cell-date">4 nov 2026</span>'
            tds.append(
                f'                <td data-op="{e(name)}"><span class="op-name">{e(name)}</span>{e(cell_body)}{note}{cell_date}</td>\n'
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
            <caption>Misma tabla en Casinos y al pie de cada ficha. Sin insignia de ganador. Si el dato no está en la ficha ni en Actualidad, la celda dice no verificado.</caption>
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
"""


def org() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "Planeta Ruleta",
        "url": f"{HOST}/",
        "logo": f"{HOST}/logo-saturn.png",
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
    return f"""<aside class="canal-cta" aria-labelledby="canal-cta-title">
        <p class="canal-kicker">Canal · +18</p>
        <p class="canal-title" id="canal-cta-title">El dato queda en la página. El aviso, en el canal.</p>
        <p>Cuando hay una alerta con fuente, sale en Telegram. Esta invitación no es un enlace de afiliado y no abre un depósito.</p>
        <p class="canal-cta-action"><a href="{SITE_CTA_TG_URL}" data-site-cta-tg target="_blank" rel="noopener" data-cta="telegram" data-cta-location="{e(location)}">Súmate al canal</a></p>
      </aside>"""


SATURN = "/assets/saturn-exact.png"


def brand() -> str:
    return f'<a class="brand" href="/"><img src="{SATURN}" alt="" width="34" height="26" /><span>Planeta Ruleta</span></a>'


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
    <a class="brand" href="/"><img src="{SATURN}" alt="" width="36" height="26" /><span class="brand-name">Planeta Ruleta</span></a>
    {chrome}
    <div class="pr-right">
      <button class="tone" type="button" aria-label="Cambiar tono: oscuro o claro"><span class="lbl o" data-t="oscuro">Oscuro</span><span class="sw" aria-hidden="true"></span><span class="lbl o" data-t="claro">Claro</span></button>
      <a class="pr-join" href="https://t.me/planetaruleta" target="_blank" rel="noopener" data-cta="telegram" data-cta-location="nav">Súmate al canal</a>
    </div>
  </div>
  <div class="pr-masthead wrap">
    <p class="wordmark home" aria-hidden="true">Planeta Ruleta</p>
    <div class="dateline">{dateline}<p class="motto">El mundo de los casinos, sin rodeos</p><span>En español, para Latinoamérica</span></div>
  </div>
</header>"""


def footer(path: str) -> str:
    nav = render_chrome.load_nav()
    chrome = render_chrome.render_footer(path, nav)
    return f"""<footer class="site-foot">
    {brand()}
    <span>+18 · sin puntaje · Una licencia offshore no es una licencia local de tu país.</span>
    {chrome}
    <p class="foot-legal">
      +18 · no somos un casino · Una licencia offshore no es una licencia local de tu país. · <a href="mailto:planetaruleta@protonmail.com">planetaruleta@protonmail.com</a> · <a href="https://www.planetaruleta.com/">planetaruleta.com</a><br />
      Planeta Ruleta © <span data-year></span>
    </p>
  </footer>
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
  <link rel="icon" href="/favicon.svg?v=saturn" type="image/svg+xml" />
  <link rel="icon" href="/favicon.ico?v=saturn" sizes="any" />
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=saturn" />
  <link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png?v=saturn" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=saturn" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:type" content="{e(og_type)}" />
  <meta property="og:url" content="{e(url)}" />
  <meta property="og:description" content="{e(description)}" />
  <meta property="og:image" content="{HOST}/assets/og-planeta-ruleta.jpg" />
  <meta property="og:locale" content="es_LA" />
  <meta property="og:site_name" content="Planeta Ruleta" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(description)}" />
  <meta name="twitter:image" content="{HOST}/assets/og-planeta-ruleta.jpg" />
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
</head>"""


def page(title: str, description: str, path: str, graph: list, body: str, og_type: str = "article", with_toc: bool = False, dateline: str = "") -> str:
    wrap = "wrap with-toc" if with_toc else "wrap"
    return f"""{head(title, description, path, graph, og_type)}
<body>
  {mast(path, dateline)}
  <main id="contenido">
    <div class="{wrap}">
      {body}
      {footer(path)}
    </div>
  </main>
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
        "No. No hay puntaje ni puesto. La comparación repite hechos declarados en las fichas o en Actualidad. Si el dato no está, la celda dice no verificado.",
    ),
    (
        "¿Qué fichas están en Casinos?",
        "Siete: Rainbet, Shuffle, Stake, Cloudbet, Roobet, Duelbits y Goated. No hay puntaje ni enlace de afiliado.",
    ),
    (
        "¿El enlace de afiliado está activo?",
        "No. En cada ficha el espacio está y dice enlace de afiliado no activo. No hay botón de juego ni código para cargar.",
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
        <p class="sub">La tira corta sigue en <a href="/#mesa">la home</a>. Los siete nombres abren su ficha. Antes de retirar, <a href="/retiros/">retiros</a>. Para clones y bonos falsos, <a href="/seguridad/">seguridad</a>. Las cuentas están en <a href="/calculadoras/">calculadoras</a>.</p>
      </section>
      {affiliate_html()}
      <section class="cmp-sec" id="comparacion" aria-labelledby="comparacion-title">
        <h2 id="comparacion-title">Comparación declarada</h2>
        <p class="cmp-note">Las siete fichas. Hechos de las fichas y de Actualidad. Hueco = no verificado, con fecha. La fecha de esta página es el 4 nov 2026. Cada dato trae la suya en la fila Última revisión.</p>
        {compare_table()}
      </section>
      <section class="block" id="faq" aria-labelledby="faq-title">
        <h2 id="faq-title">Preguntas</h2>
        {faq_html(INDEX_FAQS)}
      </section>
      {canal_cta_html("mesa-canal")}
"""
    dateline = '<span>Fecha de la página, <time datetime="2026-11-04">4 de noviembre de 2026</time></span>'
    return page(title, description, path, graph, body, og_type="website", dateline=dateline)


FICHAS = {
    "rainbet": {
        "name": "Rainbet",
        "h1": "Rainbet: ficha de casino",
        "title": "Rainbet: licencia, KYC y welcome (ficha) | Planeta Ruleta",
        "description": "Rainbet declara licencia de Anjouan y un welcome x40 o sin ese rollover. Sin puntaje. Una licencia offshore no es una licencia local de tu país. +18.",
        "modified": "2026-11-04",
        "lede": [
            "Rainbet está en Casinos como operador crypto/offshore: la casa declara licencia de Anjouan y un welcome con dos caminos.",
            "Esta ficha no pone nota ni abre un depósito. Junta la fila, las señales y lo que sigue sin verificar. Revisar la ley local es responsabilidad tuya. +18.",
        ],
        "sheet": [
            ("Empresa", "Los términos de rainbet.com (verificado el 10 nov 2026) nombran a Rain Group Ltd, con registro de empresa 16077; el JSON-LD de su homepage (verificado el 10 nov 2026) dice que RBGAMING N.V. opera Rainbet. No tenemos evidencia que aclare la relación entre ambas entidades."),
            ("Licencia", "En el registro de anjouangaming.com (verificado el 10 nov 2026) figura Rain Group Ltd, número ALSI-152406029-FI2, asociado a rainbet.com, con estado \"valid\" y vencimiento 13 jun 2027. Esta observación del registro no confirma su validez jurídica ni supone una licencia local de tu país."),
            ("Monedas", "FAQ de rainbet.com, 25 SEP 2026: BTC, ETH, LTC, XRP, SOL, TRX, BNB, USDT y USDC. Redes: no verificado · 03 OCT 2026."),
            ("Idiomas", "JSON-LD knowsLanguage: en, ar, es, fr, ja, pt, ru, tr, zh (homepage, 03 OCT 2026)."),
            ("Última revisión", "Fila de la ficha: 25 SEP 2026. RakeBoosts: 05 OCT 2026. Señales de lobby: Daily Race 03 OCT 2026, Daily Race 26 SEP 2026 y torneo Gates of Olympus 30 SEP 2026. Brewers–Rays: 22 OCT 2026. Huecos marcados al armar la ficha: 03 OCT 2026."),
        ],
        "licencia_note_html": '<p>Qué se puede verificar y qué no: <a href="/guias/rainbet-que-se-puede-verificar/">Rainbet, licencia y sitios oficiales</a>.</p>',
        "fuentes": [
            ("rainbet.com", "https://rainbet.com/"),
            ("Rewards overview", "https://help.rainbet.com/en/articles/9171035-rewards-overview"),
            ("Terms", "https://rainbet.com/terms"),
            ("Homepage JSON-LD (8 nov 2026 06:48:17 IL)", "https://rainbet.com/"),
            ("Terms (8 nov 2026 06:48:25 IL)", "https://rainbet.com/terms"),
            ("Registro anjouangaming.com (8 nov 2026 21:52:29 IL)", "https://anjouangaming.com/license-register/"),
            ("AML", "https://rainbet.com/aml"),
            ("Daily Race", "https://rainbet.com/daily-race"),
            ("Torneo Gates of Olympus", "https://rainbet.com/promotions/gates-of-olympus-2500-multiplier-mayhem-40k-tournament"),
            ("Brewers–Rays", "https://rainbet.com/promotions/brewers-rays"),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "El FAQ declara criptos, entre ellas USDT, y también bank transfers, cards y gift cards. La tira de la home sigue en la clase crypto · fiat/cards. La tabla de esta ficha lista las criptos del FAQ. Redes: no verificado.",
            "Ese \"bank transfer\" es una frase del operador; no encontramos a qué bancos o países aplica.",
            "Moneda local, país por país (ayuda de Rainbet \"How to Make a Fiat Withdraw\", 29 MAY 2026, verificada el 15 OCT 2026). Para retirar, AstroPay figura en Argentina, Chile, Colombia, Ecuador, México y Uruguay. Mínimo $50 (la ayuda no aclara la moneda) y una comisión del 0,5% de la operación. Necesitas una cuenta activa de AstroPay y estar en una región donde AstroPay opere. Perú no figura en esa lista. Para depositar en moneda local no encontramos un artículo en la ayuda (búsqueda del 15 OCT 2026). Pagar o cobrar en moneda local no es una licencia local. Fuente: ayuda de Rainbet.",
            "En la homepage también está escrito un mínimo de retiro de 15 USD y apostar 1x el depósito antes de retirar. No es un plazo. Los 5 a 15 minutos de la home y de la ayuda (según Rainbet es lo habitual, con posibles revisiones de seguridad) no entran como SLA: el retiro de la ficha sigue en sin dato.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar</h3><div class="prose"><p>Guías con la lectura del 16 dic 2026: <a href="/retiros/">retiros</a>, <a href="/guias/minimo-de-retiro-cripto/">mínimo de retiro</a> y <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda</a>, <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a> y <a href="/guias/retiro-en-revision-y-rechazo/">por qué rechazan o demoran</a>.</p></div>',
        "after_faq_html": '<p class="sub">También en el sitio: <a href="/retiros/">Retiros y pagos</a>, <a href="/seguridad/">Seguridad y estafas</a> y <a href="/guias/rainbet-por-pais/">Rainbet en Colombia</a>, primero la ley, sin botón para jugar.</p>',
        "bono": [
            "El chip de la fila es el welcome, no el race ni los RakeBoosts. Camino A: 40x sobre depósito+bono (100% / 50% / 100% + 20 tiradas, mínimo 30 USD, máximo 700 USD por tramo, apuesta máxima 2% del depósito según T&C (la ayuda dice 1%), slots con RTP mayor a 97,4% fuera). Camino B: sin ese rollover; se desbloquea al jugar. Hay que optar en promotions antes de depositar. Fuente: homepage, 25 SEP 2026.",
            "El Daily Race del 03 OCT (ventana distinta del 26 SEP) y el torneo Gates of Olympus 2500 del 30 SEP son señales de lobby, con ventana publicada. No reemplazan el chip.",
            "RakeBoosts (help Rewards overview, verificado el 5 oct 2026; el artículo figura actualizado el 27 may 2026): Daily Reload +15% por 60 min; Daily Bonus, Weekly Bonus y Monthly Bonus +10% por 60 min cada uno; Affiliate Code Redemption +20% por 72 h; New Signup Bonus +15% por 24 h. No se suman ni se encolan: solo aplica el porcentaje más alto. El rakeback se reclama cada 15 min sobre el total apostado. El Daily Reload se puede reclamar 3 veces por día (cada 8 h) y vence si no se reclama dentro de 24 h. Un reward sin reclamar vence cuando se desbloquea el siguiente. Es un boost al rakeback, no un porcentaje del depósito. Ese artículo no publica la tasa base de rakeback ni cómo se calcula el boost: no hay conversión a dólares. No reemplaza el chip de welcome.",
            "Brewers–Rays (página de la promo, captura 22 OCT 2026): si los Brewers ganan la serie en 5 juegos o menos, la ganancia extra se acredita como apuesta gratis (free bet), no en efectivo. Máximo 500 USD, cupón mínimo 5 USD, solo el mercado de la serie, sin combinadas. Cierra el sáb 31 OCT 2026 a las 17:00 hora Guatemala. No reemplaza el chip de welcome.",
            ],
        "kyc": "KYC declarado: documento de identidad, selfie y prueba de domicilio. Sumsub está nombrado en el AML, no en Terms §20. Terms §20: pueden restringir la cuenta si el ID no se completa en 72 horas; la verificación puede tardar hasta 7 días hábiles; el equipo de KYC habla de 24 horas una vez Temporarily Approved. Fuente: Terms y AML, revisión de la ficha 25 SEP 2026 / rechequeo 03 OCT 2026.",
        "offshore": "Rainbet publica una licencia de Anjouan. Una licencia offshore no es una licencia local de tu país. No convierte a esta página en un casino. No hay puntaje, no hay puesto y no hay instrucciones para saltar un bloqueo. +18.",
        "senales": [
            {
                "id": "bono-rainbet-brewers-rays-2026-10-22",
                "date": "2026-10-22",
                "when": "22 OCT 2026 · Bono",
                "title": "Brewers–Rays: la ganancia extra es una apuesta gratis, no efectivo",
                "line": "Página de la promo, captura 22 OCT 2026. Máximo 500 USD. Solo el mercado de la serie. Cierra 31 OCT 17:00 hora Guatemala. No es el chip de welcome.",
            },
            {
                "id": "bono-rainbet-rakeboosts-2026-10-05",
                "date": "2026-10-05",
                "when": "05 OCT 2026 · Bono",
                "title": "RakeBoosts: boost al rakeback, no un % del depósito",
                "line": "Help Rewards overview, verificado el 05 OCT 2026. No se suman: solo el % más alto. La tasa base no está publicada. No es el chip de welcome.",
            },
            {
                "id": "lobby-rainbet-daily-race-2026-10-03",
                "date": "2026-10-03",
                "when": "03 OCT 2026 · Lobby",
                "title": "Daily Race 03 OCT: race por volumen en una ventana de 24 h",
                "line": "Página daily-race verificada el 03 OCT 2026. Ventana distinta del 26 SEP. 200 lugares. Escalera de página 1 sin signo de moneda (#1=4000). No publicamos pozo total. No es el chip de bono de la ficha.",
            },
            {
                "id": "lobby-rainbet-gates-olympus-40k-2026-09-30",
                "date": "2026-09-30",
                "when": "30 SEP 2026 · Lobby",
                "title": "Gates of Olympus 2500: torneo $40K (multiplicadores, no jackpot por caer)",
                "line": "Promo oficial verificado el 30 SEP 2026. Pozo publicado 40.000 USD, 100 lugares. No es el Daily Race ni el chip de welcome.",
            },
            {
                "id": "lobby-rainbet-daily-race-2026-09-26",
                "date": "2026-09-26",
                "when": "26 SEP 2026 · Lobby",
                "title": "Daily Race: race por volumen en una ventana de 24 h",
                "line": "Página daily-race verificada el 26 SEP 2026. 200 lugares. No publicamos pozo total. No es el chip de bono de la ficha.",
            },
            {
                "id": "bono-rainbet-x40-dual-2026-09-25",
                "date": "2026-09-25",
                "when": "25 SEP 2026 · Bono",
                "title": "Dos caminos de welcome: x40 sobre D+B o unlock sin rollover",
                "line": "Homepage, fetch 25 SEP 2026. Este es el chip de la fila.",
            },
        ],
        "faqs": [
            (
                "¿Qué licencia publica Rainbet?",
                "En el registro de anjouangaming.com (verificado el 10 nov 2026) figura Rain Group Ltd, número ALSI-152406029-FI2, asociado a rainbet.com, con estado \"valid\" y vencimiento 13 jun 2027. Esta observación del registro no confirma su validez jurídica ni supone una licencia local de tu país. Los términos de rainbet.com (verificado el 10 nov 2026) nombran a Rain Group Ltd, con registro de empresa 16077; el JSON-LD de su homepage (verificado el 10 nov 2026) dice que RBGAMING N.V. opera Rainbet. No tenemos evidencia que aclare la relación entre ambas entidades. +18.",
            ),
            (
                "¿El bono de la ficha es el Daily Race, el torneo o los RakeBoosts?",
                "No. El chip de la ficha sigue siendo el welcome: x40 sobre depósito+bono, o el camino sin ese rollover. El Daily Race (03 OCT 2026, y la ventana anterior del 26 SEP 2026) y el torneo Gates of Olympus 2500 (30 SEP 2026) son señales de lobby. Los RakeBoosts del 05 OCT 2026 son un boost al rakeback, no un porcentaje del depósito: no se suman y la tasa base no está publicada en ese help. Brewers–Rays (22 OCT 2026) es una free bet de la serie, no efectivo, y tampoco reemplaza el chip. (ver aviso: la ayuda muestra un solo camino)",
            ),
            (
                "¿El depósito es por CBU, como en un casino local?",
                "No. El FAQ declara criptos (incluye USDT) y también bank transfers, cards y gift cards. Un bank transfer en ese texto no es un cajero por CBU de un casino regulado en Argentina. El tiempo de retiro no está adoptado: la frase de 5 a 15 minutos de la home y de la ayuda no es un SLA.",
            ),
            (
                "¿Hay enlace de afiliado o código para cargar?",
                "No. El espacio está en la ficha y dice enlace de afiliado no activo. Esta página no abre una puerta de depósito.",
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
        "h1": "Bono Cloudbet y ficha de casino: paquete, KYC y retiro",
        "h1_visible": "Bono Cloudbet y ficha de casino: paquete, KYC y retiro",
        "title": "Bono Cloudbet: paquete de bienvenida, KYC y retiro",
        "description": "Bono de bienvenida de Cloudbet según sus términos: paquete, rakeback y cash drops. Qué dicen sus páginas sobre México, KYC y retiro. +18.",
        "modified": "2026-11-23",
        "lede": [
            "Según sus términos (§8.4, verificados el 25 nov 2026), el bono de bienvenida de Cloudbet es un paquete de hasta 2.500 USD en 30 días, contados desde tu primera apuesta después del primer depósito: rakeback del 10 % de la ventaja de la casa en apuestas de casino elegibles y cash drops. Lo que pasa a su calendario se reclama en 24 horas o se pierde. Ese artículo no publica un Nx. +18.",
            "Cloudbet está en Casinos como operador crypto/offshore. Esta ficha no pone nota ni abre un depósito. Los hechos salen de la versión /en del sitio, de sus términos y de su ayuda.",
        ],
        "mexico_html": """<section class="block" aria-labelledby="mexico">
          <h2 id="mexico">México: qué dicen las páginas de Cloudbet</h2>
          <div class="prose">
            <p>México es un mercado de Latinoamérica entre otros. Esto es lo que dicen las páginas de Cloudbet sobre ese mercado.</p>
            <ul>
              <li>México no está entre las 22 jurisdicciones que listan sus términos (§7.1.3, verificados el 25 nov 2026). La misma cláusula excluye también cualquier jurisdicción donde su oferta sea ilegal y deja en ti confirmar si el juego online es legal donde estás.</li>
              <li>Sus términos (§21.1.5, verificados el 25 nov 2026) exigen verificar tu identidad cuando tus depósitos acumulados llegan a 2.200 USD, y pueden pedirte la verificación en cualquier momento. Su ayuda de niveles de verificación (artículo 415596, "What are Cloudbet's verification levels?", verificada el 25 nov 2026) describe el nivel 2 como foto del documento, prueba de domicilio y verificación de rostro. Para empezar no necesitas ningún nivel.</li>
              <li>Su ayuda de métodos de pago (artículo 103366, fechada el 7 oct 2026, verificada el 25 nov 2026) dice que Cloudbet acepta depósitos en criptomonedas y que, si no tienes cripto, la compra pasa por Swapped, un proveedor tercero. La tabla de Swapped en esa ayuda incluye SPEI en la fila de México.</li>
              <li>Su ayuda de retiros (artículo 103213, verificada el 25 nov 2026) describe retiros en cripto.</li>
            </ul>
            <p>Una licencia offshore no es una licencia local de tu país.</p>
            <p>Revisar la ley local es responsabilidad tuya. +18.</p>
          </div>
        </section>""",
        "sheet": [
            ("Empresa", "Halcyon Super Holdings B.V. (148526), nombrada en el help de licencias. Domicilio: no verificado · 03 OCT 2026."),
            ("Licencia", "Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Help, 03 OCT 2026. Una licencia offshore no es una licencia local de tu país."),
            ("Monedas", "Clase crypto · buy card (Swapped). La ayuda lista 29 criptomonedas con sus redes; BTC y BCH por su mainnet y por BNB Smart Chain (23 NOV 2026). No copiamos el catálogo completo."),
            ("Idiomas", "no verificado · 03 OCT 2026. Esta ficha está en español de Latinoamérica; eso no dice qué idiomas publica el operador."),
            ("Última revisión", "Licencia y sportsbook: 03 OCT 2026. Monster Mash: 22 OCT 2026. Bono (paquete y giros), criptos, depósito y apuesta mínimos, y retiros (paso a paso): 23 NOV 2026. KYC, métodos de pago (Swapped) y países restringidos: 04 NOV 2026."),
        ],
        "fuentes": [
            ("cloudbet.com/en", "https://www.cloudbet.com/en"),
            ("Sports", "https://www.cloudbet.com/en/sports"),
            ("Terms", "https://www.cloudbet.com/en/help/terms"),
            ("Depósito mínimo (ES)", "https://www.cloudbet.com/es/support/articles/103215-se-requiere-un-minimo-de-deposito"),
            ("Apuesta mínima (ES)", "https://www.cloudbet.com/es/support/articles/103336-cual-es-la-apuesta-minima"),
            ("Jurisdicciones no disponibles", "https://www.cloudbet.com/en/support/articles/101693-in-which-jurisdictions-is-cloudbet-not-available"),
            ("Jugadores de Sudamérica", "https://www.cloudbet.com/en/support/articles/703235-does-cloudbet-accept-casino-players-from-south-america"),
            ("Licencias", "https://www.cloudbet.com/en/support/articles/107963-what-gambling-licenses-does-cloudbet-have"),
            ("Niveles de verificación", "https://www.cloudbet.com/en/support/articles/415596-what-are-cloudbet-s-verification-levels"),
            ("Documentos", "https://www.cloudbet.com/en/support/articles/103148-what-documents-are-accepted-for-account-verification"),
            ("Por qué piden verificar", "https://www.cloudbet.com/en/support/articles/455235-why-am-i-asked-to-verify-my-account"),
            ("Comprar con Swapped", "https://www.cloudbet.com/en/support/articles/324281-how-to-buy-crypto-with-swapped-on-cloudbet"),
            ("Monster Mash", "https://www.cloudbet.com/en/promotions/casino/monster-mash"),
            ("Welcome Package", "https://www.cloudbet.com/en/support/articles/249240-how-does-the-welcome-package-work"),
            ("Bono de depósito", "https://www.cloudbet.com/en/support/articles/596040-do-you-offer-a-first-deposit-bonus"),
            ("Rewards Calendar", "https://www.cloudbet.com/en/support/articles/522553-how-to-collect-rewards-from-the-rewards-calendar"),
            ("Términos de free spins", "https://www.cloudbet.com/en/promotions/casino/freespin-terms"),
            ("Cómo retirar", "https://www.cloudbet.com/en/support/articles/103213-how-do-i-withdraw-funds-from-my-cloudbet-account"),
            ("Tope diario de retiro", "https://www.cloudbet.com/en/support/articles/103199-what-is-my-maximum-daily-withdrawal-limit-on-cloudbet"),
            ("Playthrough al retirar", "https://www.cloudbet.com/en/support/articles/420121-playthrough-requirement-when-withdrawing"),
            ("Nivel de verificación en tu perfil", "https://www.cloudbet.com/en/support/articles/418629-how-to-check-my-current-verification-level"),
            ("Comisiones cripto", "https://www.cloudbet.com/en/crypto-transaction-fees"),
            ("Cuánto tarda un retiro", "https://www.cloudbet.com/en/support/articles/103214-how-long-will-my-withdrawal-take"),
            ("Tope de retiro alcanzado", "https://www.cloudbet.com/en/support/articles/494562-the-withdrawal-limit-reached-error-message"),
            ("Retiro rechazado", "https://www.cloudbet.com/en/support/articles/496954-why-is-my-withdrawal-status-showing-as-rejected"),
            ("Emails de confirmación del retiro", "https://www.cloudbet.com/en/support/articles/103152-i-m-not-receiving-withdrawal-confirmation-emails-from-cloudbet"),
            ("Cancelar un retiro", "https://www.cloudbet.com/en/support/articles/457217-can-i-cancel-my-withdrawal"),
            ("Retiro demorado", "https://www.cloudbet.com/en/support/articles/445442-why-is-my-withdrawal-taking-longer-than-expected"),
            ("Comisión de red al retirar", "https://www.cloudbet.com/en/support/articles/103189-how-do-i-check-the-withdrawal-network-fee"),
            ("Criptomonedas aceptadas", "https://www.cloudbet.com/en/support/articles/103244-what-currencies-are-accepted-on-cloudbet"),
            ("Métodos de pago (Swapped)", "https://www.cloudbet.com/en/support/articles/103366-which-payment-methods-does-cloudbet-accept"),
            ("Registro", "https://www.cloudbet.com/en/support/articles/103225-how-to-sign-up-for-a-cloudbet-account"),
            ("Juegos de casino", "https://www.cloudbet.com/en/support/articles/103241-what-are-the-different-casino-games-that-i-can-find-on-cloudbet"),
        ],
        "plata_title": "Cómo entra y sale el dinero",
        "plata": [
            "La celda de métodos es crypto · buy card (Swapped). El help, artículo actualizado el 7 OCT 2026, verificado el 25 nov 2026, dice que el depósito con tarjeta pasa por Swapped: se elige depositar con tarjeta y después Swapped.",
            "Criptomonedas (ayuda \"What currencies are accepted on Cloudbet?\" y términos §7.3.1, verificados el 23 nov 2026): Cloudbet lista 29 criptomonedas, cada una con sus redes. Bitcoin (BTC) se acepta por Bitcoin Mainnet y por BNB Smart Chain. Bitcoin Cash (BCH) también está en esa lista, por Bitcoin Cash Mainnet y por BNB Smart Chain. Las versiones \"bridged\" o \"wrapped\" (por ejemplo USDC.e) no se aceptan. No copiamos el catálogo completo: cada moneda se acepta solo por las redes que lista esa ayuda.",
            "Moneda local, país por país (ayuda y T&C de Cloudbet, verificados el 25 nov 2026). Cloudbet recibe cripto. Si no tienes, su ayuda dice que puedes comprarla dentro del sitio con un tercero, Swapped. La tabla de esa ayuda (\"Which payment methods does Cloudbet accept?\") lista, entre otros, SPEI en México, PSE en Colombia y Khipu o Webpay en Chile, además de Visa y Mastercard. Argentina y Perú no figuran en la tabla del artículo 103366; la ayuda remite a la lista completa de Swapped; de esa lista solo revisamos la fila de México. Eso es comprar cripto con un tercero, no un depósito en moneda local en Cloudbet. Los T&C (7.3.1) dicen que pueden aceptar, a su criterio, \"fiat currency\" según tu jurisdicción y los métodos disponibles. Pagar en moneda local no es una licencia local. Fuente: ayuda y T&C de Cloudbet.",
            "El retiro de la fila sigue sin dato. El marketing de velocidad de retiro no entra como SLA. Pagar en moneda local no es una licencia local.",
        ],
        "bono": [
            "Chip de la fila: paquete de bienvenida de hasta 2.500 USD en un programa de 30 días, y 10% del house edge en cada apuesta de casino elegible. Las apuestas de sports no suman rakeback. Terms §8.4, verificados el 25 nov 2026.",
            "El período de 30 días empieza al hacer la primera apuesta después de ese depósito (§8.4.2), no desde la hora del depósito. No hay un Nx de rollover publicado para este paquete. No inventamos uno.",
            "Cómo se cobra (ayuda y términos §8.4.3, verificados el 23 nov 2026). El paquete no se entrega de una vez: se va ganando mientras apuestas. En casino suma rakeback y un cash drop diario; en deportes, un cash drop por semana, que se desbloquea los viernes a las 00:00 UTC. Del rakeback y del cash drop diario, la mitad va directo a tu saldo y el resto pasa al Rewards Calendar: lo que se desbloquea ahí hay que reclamarlo dentro de las 24 horas o se pierde. El monto de cada cash drop lo fija Cloudbet a su criterio según tu actividad; sus términos no dan una fórmula. Al terminar llega el Cash Vault, que según la ayuda es la recompensa más grande del paquete. El paquete termina a los 30 días o al llegar a 2.500 USD, lo que pase primero, y se calcula en USDT. Para cobrar el rakeback hace falta haber juntado al menos 1 USD.",
            "No es un bono de depósito. La ayuda de Cloudbet (\"Do you offer a first deposit bonus?\", verificada el 23 nov 2026) dice que no tiene un bono de depósito tradicional: el paquete se activa con el primer depósito, de cualquier monto, sin código. Rakeback no es un match: la diferencia está en la guía de cashback, rakeback y lossback.",
            "Giros gratis. Su ayuda y sus términos (§8.4) describen el paquete de bienvenida con rakeback y cash drops; los giros no figuran en esa lista. Sus términos de free spins (verificados el 23 nov 2026) dicen que solo los recibe quien fue avisado por Cloudbet o usó un código válido, que el número de giros lo fija Cloudbet y que el requisito de apuesta del bono se ve en el menú Rewards cuando ese bono se acredita. Duran 7 días desde que se acreditan, salvo que el menú Rewards diga otra cosa; lo que ganas con ellos entra como fondos de bono, y una vez activado ese bono hay 24 horas para cumplir el requisito. Las apuestas en slots cuentan el 100 %, otros juegos de casino el 10 % y los provably fair no cuentan. Hace falta verificar el teléfono. Perú figura en su lista de países excluidos de las ofertas de giros, aunque no esté en la lista de países restringidos de la sala. El 23 nov 2026 no había una oferta pública de giros en su página de promociones: no tenemos dato de cuántos giros da ni con qué requisito.",
            "Bono sin depósito. Sus términos (§8.7) tienen una cláusula general: las ganancias de un bono sin depósito solo se retiran después de cumplir su requisito de apuesta y las condiciones de la oferta, como un depósito mínimo. En su página de promociones y en su centro de ayuda, verificados el 23 nov 2026, no había una oferta sin depósito: no figuraba entre las promociones publicadas. Si te la ofrecen por mensaje privado o en un sitio que no es el de Cloudbet, lee primero la guía sobre bonos falsos que piden pagar para retirar.",
            "Monster Mash (página de la promo, captura 22 OCT 2026) es una señal de lobby: pozo de 2.000 USD, top 30, apuesta mínima 1 USD, ranking por el multiplicador más alto de una sola jugada, pago en USDT. Ventana: 22 OCT 01:00 → 24 OCT 00:59 hora Guatemala. No reemplaza el chip.",
        ],
        "retiro_html": '<h3 id="como-retirar">Cómo retirar de Cloudbet, paso a paso</h3><div class="prose retiro" id="como-retirar-bloque"><p><small>Ayuda de Cloudbet y sus términos (versión del 30 sep 2026), verificados el 23 nov 2026. Lo que dice Cloudbet va con su página y su fecha; lo demás es nuestra explicación.</small></p><p><strong>Paso a paso</strong> (ayuda "How do I withdraw funds from my Cloudbet account?"; la página no muestra fecha):</p><ol><li>Selecciona el ícono de tu perfil y después "Withdraw".</li><li>Elige la moneda.</li><li>Completa lo que te pida: la red, la dirección de la billetera que recibe, el monto y, si activaste la verificación en dos pasos (2FA), el código.</li><li>Selecciona "Withdraw" y después "Confirm".</li><li>Confirma el retiro: con el link del email que te manda Cloudbet, si te registraste con email, o en Telegram, si te registraste ahí.</li></ol><p>La misma ayuda dice que, antes de confirmar, te muestra la comisión que cobra la red; que el mínimo de retiro cambia según la cripto (su página de comisiones tiene una tabla por moneda y red; no copiamos esas cifras), y que Cloudbet no responde por pérdidas si cargas un dato incorrecto. Nuestra recomendación: copia la dirección desde tu billetera y revisa que la red sea la misma en los dos lados.</p><p><strong>Cuánto puedes retirar por día</strong> (ayuda "What is my maximum daily withdrawal limit on Cloudbet?", fechada el 7 oct 2026):</p><ul><li>Sin verificar o con nivel 1: 2.200 USD por día.</li><li>Con nivel 2: sin tope diario, aunque los retiros grandes pasan por una revisión adicional. La ayuda no publica a partir de qué monto.</li></ul><p>Si mandaste tus documentos y están en revisión, el tope de 2.200 USD por día sigue hasta que te aprueben: según la ayuda, mandar los documentos no lo quita. Si llegas al tope a las 10:00, se renueva a las 10:00 del día siguiente (ayuda sobre el error "Withdrawal limit reached", fechada el 2 sep 2026). Este tope de retiro (2.200 USD por día) es distinto del tope de depósito sin nivel 2 (2.200 USD acumulados de por vida): los dos están en <a href="#riesgo">Condiciones y riesgo</a>, en esta ficha.</p><p><strong>Playthrough: cuánto hay que apostar antes de retirar.</strong> Los términos y la ayuda de Cloudbet no dan la misma cifra:</p><ul><li><strong>Términos (§8.8, versión del 30 sep 2026):</strong> al menos el total de tus depósitos, y Cloudbet puede reducir ese requisito a su criterio.</li><li><strong>Ayuda ("Playthrough requirement when withdrawing", fechada el 7 oct 2026):</strong> sin verificar, el 100 % de tus depósitos y de los tips que cobraste; verificado, el 25 %. Solo cuentan las apuestas de casino o deportes ya liquidadas, ganes o pierdas. El avance se ve al elegir la moneda en la pantalla de retiro.</li></ul><p>La ayuda del playthrough no dice qué nivel cuenta como verificado. En otro artículo de la ayuda ("How to check my current verification level", fechado el 2 feb 2026), la etiqueta "Account Verified" de tu perfil es la verificación completa: teléfono, documento y comprobante de domicilio. Cómo es en otras salas: <a href="/guias/antes-de-retirar-rollover-kyc/">antes de retirar: rollover y KYC</a>. Nuestra lectura: apostar el depósito es exponerlo a <a href="/guias/rtp-ventaja-casa-ruleta/">la ventaja de la casa</a>.</p><p><strong>Comisiones: tres páginas de Cloudbet, dos versiones.</strong></p><ul><li><strong>Términos (§7.1.10):</strong> Cloudbet se reserva el derecho de aplicar un cargo de hasta 5 % sobre depósitos y retiros para cubrir costos de transacción ("a handling charge of up to 5% on deposits and withdrawals").</li><li><strong>Página de comisiones cripto (sin fecha en la página):</strong> "Cloudbet does not charge deposit fees". En cada retiro se paga una comisión fija para cubrir el costo de mover la cripto; la fija la red y, según esa página, "can fluctuate without notice".</li><li><strong>Ayuda ("How do I check the withdrawal network fee?", fechada el 11 abr 2025):</strong> la comisión de retiro la cobra la red y cambia según la cripto y la red; "Cloudbet doesn’t charge any additional withdrawal fees".</li></ul><p>No conciliamos esas versiones: te mostramos las tres páginas. Según la ayuda, la comisión de red se muestra antes de confirmar; revisa esa cifra antes de seleccionar "Confirm".</p><p><strong>Cuánto tarda, según Cloudbet.</strong> Sus términos (§7.5.11) dicen que los retiros cripto "typically" se procesan dentro de las 24 horas desde la aprobación, sujeto a que se completen los controles de KYC que correspondan, y que son "estimated timeframes only". La ayuda "How do I withdraw funds from my Cloudbet account?" dice que los retiros "typically" se procesan al instante una vez confirmados, y la ayuda "How long will my withdrawal take?", que la mayoría de los retiros cripto se procesa al instante; si el tuyo tarda más de 24 horas desde que lo pediste, la ayuda pide escribir a soporte. Las demoras que nombra la ayuda (fechada el 14 oct 2025) son la congestión de la red, una revisión de seguridad (sobre todo en retiros más grandes de lo habitual) y el mantenimiento de billeteras. Es lo que publica la sala, no un plazo garantizado.</p><p>Según la ayuda (fechada el 19 ago 2026), un retiro se puede cancelar mientras no salió a la blockchain, y cancelarlo para pedir otro no lo acelera: la nueva solicitud va al final de la cola. Qué significa cada estado y qué hacer si tarda: <a href="/guias/retiro-pendiente-en-revision/">retiro pendiente o en revisión</a>.</p><p><strong>Qué puede frenar o rechazar un retiro</strong> (ayuda y términos de Cloudbet):</p><ul><li>Playthrough sin completar: según la ayuda, no puedes retirar esa moneda hasta completarlo.</li><li>Tope diario: sin nivel 2, 2.200 USD por día (ver arriba).</li><li>Link de confirmación vencido: el link del email vale una hora, según la ayuda sobre los emails de confirmación (fechada el 13 oct 2026); si vence, el retiro se rechaza y hay que pedirlo de nuevo y confirmarlo desde tu email (ayuda fechada el 29 ene 2026).</li><li>Verificación pedida y no completada: según la ayuda, el retiro puede rechazarse, y Cloudbet también puede cancelarlo.</li><li>Un depósito anterior todavía pendiente: la ayuda lo nombra entre las razones más comunes por las que Cloudbet cancela un retiro.</li><li>Dirección señalada: los términos (§7.3.11) dicen que no procesan retiros a una dirección que identifiquen como sancionada, bloqueada, asociada a actividad ilícita o señalada por su política AML/KYC, y que eso puede llevar a suspender la cuenta.</li><li>Jurisdicción prohibida: según la ayuda (fechada el 3 oct 2026), si te conectas desde una jurisdicción prohibida tienes que retirar tu saldo elegible y después la cuenta se cierra.</li></ul><p><strong>Retiros solo desde tu cuenta.</strong> Los términos (§7.5.5) dicen que solo aceptan pedidos de retiro hechos desde las páginas de tu cuenta ("My Account") y que sus empleados y agentes no están autorizados a mover cripto de ninguna otra forma. Nuestra lectura: si alguien te escribe por chat, WhatsApp o Telegram para liberar un retiro, no es el canal que nombran sus términos. Más en <a href="/guias/pagar-para-retirar-bono-falso/">depositar para retirar</a>.</p><p><strong>¿En pesos o a una cuenta bancaria?</strong> Los términos (§7.3.1) dicen que Cloudbet puede aceptar, a su criterio, depósitos y retiros en las criptos que lista "and in fiat currency", según tu jurisdicción y los métodos que tengas disponibles. La ayuda de métodos de pago (fechada el 7 oct 2026) describe depósitos en cripto y la compra de cripto dentro del sitio con un tercero, Swapped. En las páginas de ayuda que revisamos no hay un retiro en moneda fiat ni por un método local para Latinoamérica. Esta ficha no te promete un retiro en pesos ni a una cuenta bancaria.</p><p>Los términos cambian: revisa la versión vigente en la web de Cloudbet antes de pedir un retiro. No garantizamos resultados. +18. Si se te va de las manos, <a href="/juego-responsable/">busca ayuda de juego responsable</a> donde estés.</p><p>Guías con la lectura del 16 dic 2026, además de este paso a paso: <a href="/retiros/">retiros</a>, <a href="/guias/cuanto-tarda-un-retiro-cripto/">cuánto tarda</a>, <a href="/guias/retiro-en-revision-y-rechazo/">revisión o rechazo</a>, <a href="/guias/minimo-de-retiro-cripto/">mínimo de retiro</a> y <a href="/guias/retiro-pendiente-en-revision/">qué significa pendiente</a>.</p></div>',
        "kyc_guide_html": '<div class="prose"><p>Registro en corto (ayuda, verificada el 25 nov 2026): te registras con email y contraseña, o con Google o GitHub, y activas la cuenta desde el email de confirmación. Registrarte no es verificarte: sin nivel 2 rigen los topes de 2.200 USD. Depósito mínimo: su ayuda en español dice "Todos los depósitos deben ser de mínimo $1 USD" y, más abajo, que la mayoría está por debajo de 1 USD, "por lo general de $0,10 a $0,50 USD o su equivalente". El monto mínimo exacto de cada moneda aparece en la pantalla de depósito. Apuesta mínima: en deportes, su ayuda y sus términos dan cifras distintas. En casino no encontramos un mínimo general publicado en su ayuda ni en sus términos, y para esports su ayuda no publica un mínimo aparte (verificado el 23 nov 2026).</p><p>El paso a paso del registro, la lista completa de países restringidos, los documentos del KYC, el depósito y la apuesta mínima están en la <a href="/guias/cloudbet-registro-paises-kyc/">guía de registro, países y KYC de Cloudbet</a>.</p></div>',
        "juegos_guide_html": '<div class="prose"><p>Casino con bitcoin y otras criptos: la ayuda de Cloudbet (verificada el 4 nov 2026) agrupa el casino en Originals, slots, casino en vivo, juegos de mesa RNG, crash y arcade, con más de 100 estudios. Según esa ayuda, la verificación provably fair aplica a sus Originals: Mines, Dice, Advance Dice y Plinko.</p><p>Plinko en Cloudbet: filas, niveles, RTP declarado, BOOST con recargo y cómo verificar una tirada, según las páginas de Cloudbet, están en la <a href="/guias/plinko-cloudbet/">guía de Plinko en Cloudbet</a>. Aquí no repetimos esas cifras.</p></div>',
        "kyc": "KYC declarado por niveles. Level 2: foto del documento, prueba de domicilio y verificación de rostro. Sumsub está en Terms §21.1.3; el artículo de niveles no lo nombra. El help dice que verificar es opcional y que pueden pedir la verificación en cualquier momento. Hasta completar el Level 2, el help publica un tope de 2.200 USD en depósitos acumulados de por vida y de 2.200 USD por día en retiros; esos topes no están en la celda de la tabla. Disparador fijo: según sus términos (§21.1.5), Cloudbet pide verificar tu identidad cuando tus depósitos acumulados llegan a 2.200 USD o los superan; hasta completarla, depósitos y retiros pueden quedar restringidos y los fondos, bloqueados. Fuente: help y Terms (versión del 30 SEP 2026), verificados el 25 nov 2026.",
        "kyc_html": ' Registro, países restringidos y los niveles, en una guía aparte: <a href="/guias/cloudbet-registro-paises-kyc/">Cloudbet, registro y KYC</a>.',
        "offshore": "Cloudbet publica Curaçao Gaming Authority, OGL/2024/328/0599, a nombre de Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. Esta ficha no rankea operadores y no explica cómo evadir un bloqueo. +18.",
        "senales": [
            {
                "id": "lobby-cloudbet-monster-mash-2026-10-22",
                "date": "2026-10-22",
                "when": "22 OCT 2026 · Lobby",
                "title": "Monster Mash: pozo de $2.000, top 30, pago en USDT",
                "line": "Página de la promo, captura 22 OCT 2026. Mínimo $1. Ranking por el multiplicador más alto. No es el chip de welcome.",
            },
        ],
        "faqs": [
            (
                "¿El bono de Cloudbet es un match con rollover?",
                "No, en lo publicado en Terms §8.4 (verificados el 25 nov 2026). Es un paquete de hasta 2.500 USD en 30 días y un rakeback del 10% del house edge en apuestas de casino elegibles. Ese artículo no publica un Nx. Los 30 días empiezan con la primera apuesta después del depósito.",
            ),
            (
                "¿Las apuestas de sports suman rakeback?",
                "No. Terms §8.4 dicen que las apuestas de sports no suman rakeback. El sportsbook sí está declarado: /en/sports, título \"Crypto Sports Betting\", 03 OCT 2026.",
            ),
            (
                "¿Qué licencia publica Cloudbet?",
                "El help de licencias nombra Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. El enlace de afiliado de esta ficha no está activo. +18.",
            ),
            (
                "¿Puedo depositar en Cloudbet en moneda local o desde mi banco?",
                "Según su ayuda de métodos de pago (artículo 103366, fechada el 7 oct 2026, verificada el 25 nov 2026), Cloudbet acepta depósitos en criptomonedas. Si no tienes cripto, la compra pasa por Swapped, un proveedor tercero; su tabla lista métodos por país, entre ellos SPEI en México. Sus términos (§7.3.1, verificados el 25 nov 2026) dicen que también pueden aceptar moneda fiat, a su criterio, según tu jurisdicción y los métodos disponibles. Pagar en moneda local no es una licencia local. +18.",
            ),
            (
                "¿Desde qué países no se puede usar Cloudbet?",
                "Su ayuda (fechada el 30 SEP 2026) y sus Terms (§7.1.3) listan 22 jurisdicciones restringidas, entre ellas Estados Unidos y sus territorios, Reino Unido, España, Francia, Alemania, Países Bajos, Australia, Japón y Cuba. Verificado el 25 nov 2026. La lista completa y cómo leerla están en la guía de registro, países y KYC de Cloudbet. Revisar la ley local es responsabilidad tuya. +18.",
            ),
            (
                "¿México está en la lista de países restringidos de Cloudbet?",
                "No. Sus términos (§7.1.3, verificados el 25 nov 2026) listan 22 jurisdicciones restringidas y México no está entre ellas. La misma cláusula excluye también cualquier país donde su oferta sea ilegal y dice que confirmar si el juego online es legal donde estás es responsabilidad tuya. Eso no es una licencia local. +18.",
            ),
            (
                "¿Cloudbet acepta jugadores de Sudamérica?",
                "Su ayuda (fechada el 11 JUN 2026, verificada el 25 nov 2026) dice que ningún país de Sudamérica está en su lista de jurisdicciones restringidas. Eso no es una licencia local ni dice que el juego online sea legal donde estás. +18.",
            ),
            (
                "¿Cómo funciona el bono de bienvenida de Cloudbet?",
                "Según su ayuda y sus términos (§8.4, verificados el 23 nov 2026), es un paquete de hasta 2.500 USD que se va ganando en 30 días: rakeback del 10 % del house edge y cash drops diarios en casino, y un cash drop semanal en deportes, más un Cash Vault al final. Se activa con el primer depósito, de cualquier monto. Parte de lo que ganas pasa a un calendario y hay que reclamarlo dentro de las 24 horas o se pierde. Su ayuda de seguimiento cuenta los 30 días desde el primer depósito; los términos, desde la primera apuesta después de ese depósito. +18.",
            ),
            (
                "¿Cloudbet da giros gratis?",
                "No como parte del paquete de bienvenida. Su ayuda y sus términos (§8.4) describen ese paquete con rakeback y cash drops, sin giros. Según sus términos de free spins (verificados el 23 nov 2026), los giros llegan solo si Cloudbet te avisa o si usas un código válido; duran 7 días desde que se acreditan, salvo que el menú Rewards diga otra cosa, lo que ganas entra como bono con requisito de apuesta y piden verificar el teléfono. Perú está en su lista de países excluidos de esas ofertas. El 23 nov 2026 no había una oferta pública de giros en su página de promociones: no tenemos dato de cuántos da ni con qué requisito.",
            ),
            (
                "¿Cloudbet tiene bono sin depósito?",
                "No encontramos uno vigente: no figuraba entre las promociones de su página de promociones ni en su centro de ayuda (verificados el 23 nov 2026). Sus términos (§8.7) solo traen una regla general: las ganancias de un bono sin depósito se retiran después de cumplir su requisito de apuesta y las condiciones de la oferta, como un depósito mínimo. Aparte, su ayuda dice que no tiene un bono de depósito tradicional, sino el paquete de bienvenida. Si alguien te ofrece un bono a cambio de pagar para retirar, es la señal de alerta que explicamos en la guía de bonos falsos.",
            ),
            (
                "¿Cómo me registro en Cloudbet?",
                "Según su ayuda (verificada el 25 nov 2026), con email y contraseña, o con una cuenta de Google o GitHub; después activas la cuenta desde el email de confirmación. Verificar la identidad es otro paso y, hasta el nivel 2, rigen los topes de 2.200 USD. Antes de registrarte, revisa que tu país no esté en su lista de jurisdicciones restringidas. El paso a paso está en la guía de registro, países y KYC de Cloudbet. +18.",
            ),
            (
                "¿Cuál es el depósito mínimo en Cloudbet?",
                "Depende de la cripto y de la red. Su ayuda en español (verificada el 23 nov 2026) dice primero: \"Todos los depósitos deben ser de mínimo $1 USD\". Más abajo, la misma página dice: \"La mayoría está por debajo de $1 USD (por lo general de $0,10 a $0,50 USD o su equivalente)\". Las dos frases siguen publicadas y no las conciliamos. Según esa ayuda, el monto mínimo exacto de cada moneda se ve en la pantalla de depósito antes de enviar, y \"Los depósitos por debajo de ese monto no se tramitarán ni se acreditarán en tu cuenta\".",
            ),
            (
                "¿Cuál es la apuesta mínima en Cloudbet?",
                "En deportes, su ayuda en español dice: \"La apuesta mínima estándar es de 0,10 USD (o su equivalente en criptomoneda). Algunos eventos pueden requerir un mínimo más alto, dependiendo del mercado.\" Sus términos (§13.1, publicados en inglés) dicen otra cifra: \"minimum stake of 0.0000001 cryptocurrency or equivalent in fiat in odds betting\". Las dos páginas no coinciden (verificado el 23 nov 2026). En casino no encontramos un mínimo general publicado en su ayuda ni en sus términos. Para esports, su ayuda no publica un mínimo aparte (búsqueda en su centro de ayuda, 23 nov 2026).",
            ),
            (
                "¿Cómo retiro dinero de Cloudbet y cuánto tarda?",
                "En cripto, desde tu perfil en \"Withdraw\": eliges moneda y red, pegas la dirección y confirmas con el link del email (o en Telegram, si te registraste ahí); sus términos (§7.5.11) dicen que los retiros cripto \"typically\" se procesan dentro de las 24 horas desde la aprobación, sujeto al KYC, y su ayuda, que la mayoría se procesa al instante y que, si uno tarda más de 24 horas desde que lo pediste, hay que escribir a soporte: es lo que publica la sala, no un plazo garantizado. Sin nivel 2 de verificación el tope de retiro es de 2.200 USD por día; el paso a paso, el playthrough y las comisiones están en Cómo retirar de Cloudbet, en esta ficha (verificado el 23 nov 2026).",
            ),
            (
                "¿Cloudbet pide KYC para retirar?",
                "No para empezar: según su ayuda, sin verificar puedes depositar, apostar y retirar con topes de 2.200 USD en depósitos acumulados y 2.200 USD de retiro por día. Sus términos (§21.1.5) exigen verificar la identidad cuando tus depósitos acumulados llegan a 2.200 USD, y pueden pedirla en cualquier momento; un retiro puede rechazarse si te pidieron verificar y no lo completaste. La revisión manual puede tardar hasta 24 horas, según la ayuda (verificada el 4 nov 2026).",
            ),
            (
                "¿Cloudbet tiene Plinko?",
                "Sí. Su ayuda (verificada el 4 nov 2026) lo lista entre sus juegos arcade y entre los Originals con verificación provably fair. RTP declarado, filas, niveles, BOOST y cómo verificar una tirada: Cloudbet Plinko: RTP, BOOST y verificación.",
                ("/guias/plinko-cloudbet/", "Cloudbet Plinko: RTP, BOOST y verificación"),
            ),
            (
                "¿Cloudbet es un casino de bitcoin?",
                "Es un casino y sportsbook cripto: su ayuda \"What currencies are accepted on Cloudbet?\" y sus términos (§7.3.1, verificados el 23 nov 2026) listan 29 criptomonedas, cada una con sus redes. Bitcoin (BTC) se acepta por Bitcoin Mainnet y por BNB Smart Chain. Bitcoin Cash (BCH) también está en esa lista, por Bitcoin Cash Mainnet y por BNB Smart Chain. Las versiones \"bridged\" o \"wrapped\" (por ejemplo USDC.e) no se aceptan. No copiamos el catálogo completo: cada moneda se acepta solo por las redes que lista esa ayuda. Si no tienes cripto, la compra con tarjeta o método local pasa por un tercero, Swapped. Sus términos (verificados el 4 nov 2026) dicen que tiene licencia de la Curaçao Gaming Authority (OGL/2024/328/0599); no es una licencia de tu país. +18.",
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
                "line": "Ventana publicada por Goated del 21 dic 2026 16:00 UTC al 4 feb 2027 16:00 UTC. Precio, vendedor y porcentaje de participación no se revelaron.",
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
        "ó camino sin WR",
        "Welcome con dos caminos declarados. Licencia de Anjouan, según la casa. Retiro sin SLA.",
    ),
    (
        "shuffle",
        "Shuffle",
        "5%",
        "HE · Bronze · cash",
        "Chip de rakeback 5% HE (Bronze). Level Up es otra señal, con números aproximados.",
    ),
    (
        "stake",
        "Stake",
        "3.5%",
        "HE · vía código",
        "Welcome publicado como rakeback 3.5% HE. La licencia citada es el certificado CGA: el pie del sitio no muestra el número de licencia (verificado el 31 oct 2026).",
    ),
    (
        "cloudbet",
        "Cloudbet",
        "$2.5k",
        "30 días · 10% RB",
        "Welcome de hasta 2.500 USD en 30 días y rakeback 10% del house edge en casino. Licencia CGA declarada en el help.",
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
            ("Welcome", "x40", "ó camino sin WR"),
            ("Lobby visto", "$40K", "Gates promo · 30 SEP"),
            ("Retiro mín.", "15", "USD citados en homepage"),
            ("KYC ventana", "72h", "Terms §20 · ID"),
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
            ("Proceso", "Sin SLA", "5–15 min no adoptado"),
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
            ("Chip", "5%", "HE · Bronze · cash"),
            ("Level Up", "aprox", "señal 02 OCT · no es el chip"),
            ("Antes de retirar", "1×", "depósito · help coin-mixing"),
            ("KYC", "ID", "antes del 1er retiro"),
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
            ("Proceso", "Sin SLA", "retiro de la ficha: sin dato"),
        ],
        "caveat_strong": "Pesos por CBU/CVU ≠ casino regulado en Argentina.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["email", "datos", "ID", "domicilio"],
        "big": "Sin dato",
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
            ("Welcome", "3.5%", "HE · vía código"),
            ("Ejemplo", "1 BTC", "a 2% HE → 0,0007 BTC"),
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
        "big": "Sin dato",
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
            ("Welcome", "$2.5k", "tope · 30 días"),
            ("Rakeback", "10%", "HE · casino"),
            ("Retiro", "Sin dato", "sin SLA en la fila"),
            ("KYC", "L2", "ID + domicilio + face"),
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
            ("KYC", "L2", "ID + domicilio + face"),
            ("Retiro", "Sin dato", "la fila no trae SLA"),
            ("Proceso", "Sin SLA", "el marketing de velocidad no entra"),
        ],
        "caveat_strong": "Moneda local ≠ licencia local.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["ID", "domicilio", "face"],
        "big": "L2",
        "big_label": "ID + domicilio + face",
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
            ("Retiro", "Sin dato", "sin dato en la fila"),
            ("KYC", "L2", "pasaporte, licencia o gobierno"),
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
            ("KYC", "L2 ID", "pasaporte, licencia o gobierno"),
            ("Retiro", "Sin dato", "la fila no trae SLA"),
            ("Proceso", "Sin SLA", "sin horas en esta ficha"),
        ],
        "caveat_strong": "Moneda local ≠ licencia local.",
        "caveat": "Offshore no es un casino regulado en tu país.",
        "chain": ["pasaporte", "licencia", "documento de gobierno"],
        "big": "L2",
        "big_label": "pasaporte, licencia o gobierno",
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


def facts_html(facts: list[tuple[str, str, str]]) -> str:
    cells = []
    for k, n, s in facts:
        cells.append(
            f'<div class="fact"><div class="k">{e(k)}</div><div class="n">{e(n)}</div><div class="s">{e(s)}</div></div>'
        )
    return f'<div class="facts">{"".join(cells)}</div>'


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
    chips = '<nav class="chips" aria-label="En esta página">' + "".join(
        f'<a href="#{anchor}">{e(chip)}</a>' for anchor, _label, chip in items
    ) + "</nav>"
    return toc, chips


def render_ficha(slug: str) -> str:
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
            "image": f"{HOST}/logo-saturn.png",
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
        <section class="block" id="faq" aria-labelledby="faq-title">
          <h2 id="faq-title">Preguntas</h2>
          {faq_html(faqs)}
        </section>
      </article>
      <section class="cmp-sec" aria-labelledby="comparacion-title">
        {fold_html("comparacion", '<h2 id="comparacion-title">Comparación declarada</h2>', '''        <p class="cmp-note">La misma tabla que en <a href="/casinos/#comparacion">la comparación de las fichas</a>. Sin insignia de ganador.</p>
''' + compare_table())}
      </section>
      <section class="block" aria-labelledby="otros">
        {fold_html("", '<h2 id="otros">Otros casinos</h2>', otros_html(slug) + '''
        <p class="after"><a href="/casinos/">Todas las fichas</a> · <a href="/#mesa">Tira corta en la home</a></p>''')}
      </section>
      {canal_cta_html("mesa-canal")}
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
        "Enlace de afiliado no activo.",
        "no somos un casino",
        "sin puntaje",
        "no es un enlace de afiliado y no abre un depósito.",
        data["offshore"],
    ]
    if slug in {"cloudbet", "goated"}:
        needles.append("Revisar la ley local es responsabilidad tuya. +18.")
    parser = _OpenCopy(tuple(needles))
    parser.feed(text)
    missing = [needle for needle, count in parser.open_hits.items() if count < 1]
    if missing:
        raise SystemExit(f"{slug} has no open copy of: {missing}")


def build_files() -> dict:
    out_index = ROOT / "casinos" / "index.html"
    files = {out_index: render_index()}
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
        if "Enlace de afiliado no activo." not in text:
            raise SystemExit(f"missing empty affiliate slot in {path}")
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
        for path, text in files.items():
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

#!/usr/bin/env python3
"""Sync the shared header nav and unified footer from content/nav.json.

Writes the blocks between these markers on every public page in
content/pages.json, plus /404.html:

  <!-- pr-chrome:nav --> ... <!-- /pr-chrome:nav -->
  <!-- pr-chrome:footer --> ... <!-- /pr-chrome:footer -->

Each page keeps its own masthead and its own legal/disclaimer lines.
Redirect stubs are left alone.

Usage:
  python3 scripts/render_chrome.py
  python3 scripts/render_chrome.py --check
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAV_JSON = ROOT / "content" / "nav.json"
PAGES_JSON = ROOT / "content" / "pages.json"

NAV_START = "<!-- pr-chrome:nav -->"
NAV_END = "<!-- /pr-chrome:nav -->"
FOOT_START = "<!-- pr-chrome:footer -->"
FOOT_END = "<!-- /pr-chrome:footer -->"

NAV_BLOCK_RE = re.compile(
    re.escape(NAV_START) + r".*?" + re.escape(NAV_END),
    re.S,
)
FOOT_BLOCK_RE = re.compile(
    re.escape(FOOT_START) + r".*?" + re.escape(FOOT_END),
    re.S,
)
LEGACY_NAV_RE = re.compile(
    r'<nav(?:\s[^>]*)?\saria-label="Principal"[^>]*>.*?</nav>',
    re.S,
)
FOOTER_RE = re.compile(r"<footer\b[^>]*>.*?</footer>", re.S)
NAV_JS_RE = re.compile(r'<script src="/js/nav\.js"[^>]*></script>')

BRAND_HEADER = (
    '<a class="brand" href="/">'
    '<img class="logo-claro" src="/img/logo-claro.png" alt="" width="36" height="24" />'
    '<img class="logo-oscuro" src="/img/logo-oscuro.png" alt="" width="36" height="24" />'
    '<span class="brand-name">Planeta Ruleta</span></a>'
)
BRAND_FOOT = (
    '<a class="brand" href="/">'
    '<img class="logo-claro" src="/img/logo-claro.png" alt="" width="34" height="22" />'
    '<img class="logo-oscuro" src="/img/logo-oscuro.png" alt="" width="34" height="22" />'
    "<span>Planeta Ruleta</span></a>"
)
FAVICON_BLOCK = """  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />"""
OG_IMAGE = "https://www.planetaruleta.com/img/og-planeta-ruleta.png"
LOGO_URL = "https://www.planetaruleta.com/img/logo-claro.png"
OLD_BRAND_RE = re.compile(
    r'<a class="brand" href="/"><img src="/assets/saturn-exact\.png" alt="" width="\d+" height="\d+" />'
    r'(?:<span class="brand-name">Planeta Ruleta</span>|<span>Planeta Ruleta</span>)</a>'
)
FAVICON_RE = re.compile(
    r'(?:  )?<link rel="icon" href="/favicon\.svg\?v=saturn" type="image/svg\+xml" />\n'
    r'(?:  )?<link rel="icon" href="/favicon\.ico\?v=saturn" sizes="any" />\n'
    r'(?:  )?<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32\.png\?v=saturn" />\n'
    r'(?:(?:  )?<link rel="icon" type="image/png" sizes="192x192" href="/icon-192\.png\?v=saturn" />\n)?'
    r'(?:  )?<link rel="apple-touch-icon" href="/apple-touch-icon\.png\?v=saturn" />'
)
OG_IMAGE_RE = re.compile(
    r'<meta property="og:image" content="https://www\.planetaruleta\.com/assets/og-(?:planeta-ruleta|saturn)\.jpg" />'
)
TWITTER_IMAGE_RE = re.compile(
    r'<meta name="twitter:image" content="https://www\.planetaruleta\.com/assets/og-(?:planeta-ruleta|saturn)\.jpg" />'
)


def esc_text(value: str) -> str:
    return html.escape(value, quote=False)


def esc_attr(value: str) -> str:
    return html.escape(value, quote=True)


def load_nav() -> dict:
    return json.loads(NAV_JSON.read_text(encoding="utf-8"))


def public_pages() -> list[tuple[str, Path]]:
    pages = json.loads(PAGES_JSON.read_text(encoding="utf-8"))["pages"]
    out = [(path, ROOT / rec["file"]) for path, rec in pages.items()]
    out.append(("/404.html", ROOT / "404.html"))
    return out


def section_for(path: str) -> str | None:
    if path.startswith("/casinos/") or path.startswith("/paises/"):
        return "casinos"
    if path.startswith("/slots/"):
        return "slots"
    if path == "/calculadoras/" or path.startswith("/calculadoras/"):
        return "calculadoras"
    if path == "/actualidad/" or path.startswith("/actualidad/") or path == "/seguridad/":
        return "actualidad"
    if path == "/retiros/" or path.startswith("/guias/"):
        return "guias"
    return None


def current_attr(path: str, href: str, section: str | None, item_id: str | None) -> str:
    href_path = href.split("#", 1)[0]
    if path == href_path or (item_id and section == item_id):
        return ' aria-current="page"'
    return ""


def render_nav(path: str, nav: dict) -> str:
    section = section_for(path)
    items = []
    for item in nav["header"]:
        label = esc_text(item["label"])
        href = esc_attr(item["href"])
        current = current_attr(path, item["href"], section, item.get("id"))
        children = item.get("children") or []
        if not children:
            items.append(
                f'      <li class="pr-nav-item"><a href="{href}"{current}>{label}</a></li>'
            )
            continue
        sub_id = f'pr-sub-{item["id"]}'
        kids = []
        for child in children:
            ch_href = esc_attr(child["href"])
            ch_label = esc_text(child["label"])
            ch_current = ' aria-current="page"' if path == child["href"].split("#", 1)[0] and "#" not in child["href"] else ""
            kids.append(f'          <li><a href="{ch_href}"{ch_current}>{ch_label}</a></li>')
        items.append(
            "\n".join(
                [
                    '      <li class="pr-nav-item has-sub">',
                    '        <div class="pr-nav-parent">',
                    f'          <a href="{href}"{current}>{label}</a>',
                    f'          <button class="pr-nav-caret" type="button" aria-expanded="false" aria-controls="{sub_id}" aria-label="Abrir {label}"></button>',
                    "        </div>",
                    f'        <ul class="pr-sub" id="{sub_id}">',
                    *kids,
                    "        </ul>",
                    "      </li>",
                ]
            )
        )
    inner = "\n".join(
        [
            '    <button class="pr-menu-btn" type="button" aria-expanded="false" aria-controls="pr-nav-panel">Menú</button>',
            '    <nav id="pr-nav-panel" class="pr-nav" aria-label="Principal">',
            '      <ul class="pr-nav-list">',
            *items,
            "      </ul>",
            "    </nav>",
        ]
    )
    return f"{NAV_START}\n{inner}\n    {NAV_END}"


FOOTER_HTML = """<footer class="pr-footer">
  <div class="pr-footer-in">
    <div class="pr-footer-top">
      <div class="pr-footer-brand">
        <a class="pr-footer-name" href="/"><img class="pr-footer-logo" src="/img/logo-oscuro.png" alt="" width="50" height="32" aria-hidden="true" />Planeta Ruleta</a>
        <p>La letra chica de los casinos, sin rodeos. Leemos los términos y te mostramos lo que dicen, con fuente y fecha.</p>
      </div>
      <nav class="pr-footer-nav" aria-label="Pie de página">
        <div><h2>Explora</h2><ul>
          <li><a href="/casinos/">Casinos</a></li>
          <li><a href="/slots/">Slots y juegos</a></li>
          <li><a href="/guias/">Guías</a></li>
          <li><a href="/calculadoras/">Calculadoras</a></li>
          <li><a href="/actualidad/">Actualidad</a></li>
        </ul></div>
        <div><h2>Ayuda</h2><ul>
          <li><a href="/retiros/">Retiros</a></li>
          <li><a href="/seguridad/">Seguridad y estafas</a></li>
          <li><a href="/faq/">Preguntas frecuentes</a></li>
          <li><a href="/juego-responsable/">Juego responsable</a></li>
        </ul></div>
        <div><h2>El sitio</h2><ul>
          <li><a href="/sobre/">Quiénes somos</a></li>
          <li><a href="/como-funciona/">Cómo funciona</a></li>
          <li><a href="/privacidad/">Privacidad</a></li>
        </ul></div>
        <div><h2>Síguenos</h2><ul>
          <li><a href="https://t.me/planetaruleta">Canal de Telegram</a></li>
          <li><a href="https://open.spotify.com/show/2sEXlDesSrC9OpmBCGpxA1">Podcast en Spotify</a></li>
          <li><a href="mailto:planetaruleta@protonmail.com">Escríbenos</a></li>
        </ul></div>
      </nav>
    </div>
    <div class="pr-footer-legal">
      <span class="pr-footer-age" aria-hidden="true">+18</span>
      <p><strong>No somos un casino. Solo para mayores de 18.</strong> Una licencia offshore no es una licencia local de tu país.</p>
      <p class="pr-footer-copy">© 2026 Planeta Ruleta</p>
    </div>
  </div>
</footer>"""


def render_footer(path: str, nav: dict) -> str:
    del path, nav
    return f"{FOOT_START}\n{FOOTER_HTML}\n{FOOT_END}"


def footer_markup() -> str:
    return render_footer("", {})


def ensure_nav_js(text: str) -> str:
    if NAV_JS_RE.search(text):
        return text
    tag = '<script src="/js/nav.js" defer></script>'
    if 'src="/js/tone.js"' in text:
        return text.replace('<script src="/js/tone.js" defer></script>', tag + '\n<script src="/js/tone.js" defer></script>', 1)
    if "</body>" in text:
        return text.replace("</body>", tag + "\n</body>", 1)
    return text + "\n" + tag + "\n"


def apply_nav(text: str, path: str, nav: dict) -> str:
    block = render_nav(path, nav)
    if NAV_BLOCK_RE.search(text):
        return NAV_BLOCK_RE.sub(block, text, count=1)
    match = LEGACY_NAV_RE.search(text)
    if not match:
        raise SystemExit(f"{path}: no principal nav to replace")
    return text[: match.start()] + block + text[match.end() :]


def apply_footer(text: str, path: str, nav: dict) -> str:
    block = render_footer(path, nav)
    marked = FOOT_BLOCK_RE.search(text)
    if marked:
        text = text[: marked.start()] + block + text[marked.end() :]
    else:
        match = FOOTER_RE.search(text)
        if not match:
            raise SystemExit(f"{path}: no footer to update")
        text = text[: match.start()] + block + text[match.end() :]
    # Drop a bare footer left beside the marked block.
    blocks = list(FOOT_BLOCK_RE.finditer(text))
    if len(blocks) != 1:
        raise SystemExit(f"{path}: want one footer chrome block")
    marked = blocks[0]
    for match in FOOTER_RE.finditer(text):
        if not (marked.start() <= match.start() and match.end() <= marked.end()):
            text = text[: match.start()] + text[match.end() :]
            break
    marked = FOOT_BLOCK_RE.search(text)
    main_end = text.rfind("</main>")
    if marked and main_end != -1 and marked.start() < main_end:
        footer = marked.group(0)
        text = text[: marked.start()] + text[marked.end() :]
        main_end = text.rfind("</main>")
        text = text[: main_end + len("</main>")] + "\n" + footer + text[main_end + len("</main>") :]
    return text


def apply_brand(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        return BRAND_HEADER if 'class="brand-name"' in match.group(0) else BRAND_FOOT

    text = OLD_BRAND_RE.sub(repl, text)
    text = text.replace(
        '<a class="brand" href="/"><img src="/assets/saturn-exact.png" alt="" width="36" height="26" /><span class="brand-name">Planeta Ruleta</span></a>',
        BRAND_HEADER,
    )
    text = text.replace(
        '<a class="brand" href="/"><img src="/assets/saturn-exact.png" alt="" width="34" height="26" /><span>Planeta Ruleta</span></a>',
        BRAND_FOOT,
    )
    return text


def apply_icons(text: str) -> str:
    if FAVICON_RE.search(text):
        text = FAVICON_RE.sub(FAVICON_BLOCK, text, count=1)
    elif 'href="/favicon.ico"' not in text and "<head>" in text:
        text = text.replace("<head>", "<head>\n" + FAVICON_BLOCK, 1)
    text = OG_IMAGE_RE.sub(f'<meta property="og:image" content="{OG_IMAGE}" />', text)
    text = TWITTER_IMAGE_RE.sub(f'<meta name="twitter:image" content="{OG_IMAGE}" />', text)
    if f'content="{OG_IMAGE}"' in text and 'og:image:width' not in text:
        text = text.replace(
            f'<meta property="og:image" content="{OG_IMAGE}" />',
            (
                f'<meta property="og:image" content="{OG_IMAGE}" />\n'
                '  <meta property="og:image:width" content="1200" />\n'
                '  <meta property="og:image:height" content="630" />\n'
                '  <meta property="og:image:alt" content="Planeta Ruleta" />'
            ),
            1,
        )
    text = text.replace(
        "https://www.planetaruleta.com/logo-saturn.png",
        LOGO_URL,
    )
    # Article images that used the old mark now use the Open Graph card.
    text = text.replace(
        f'"image": "{LOGO_URL}"',
        f'"image": "{OG_IMAGE}"',
    )
    return text


# Each page keeps its own masthead. Keep the theme toggle name aligned with its
# visible text; the label is also needed on mobile, where that text is hidden.
TONE_LABEL = "Oscuro Claro: cambiar tono"
TONE_BUTTON_RE = re.compile(r'<button\b[^>]*\bclass="tone"[^>]*>')


def apply_tone(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        button = match.group(0)
        label = f'aria-label="{esc_attr(TONE_LABEL)}"'
        if re.search(r'\saria-label="[^"]*"', button):
            return re.sub(r'aria-label="[^"]*"', label, button, count=1)
        return button[:-1] + " " + label + ">"

    return TONE_BUTTON_RE.sub(repl, text)


def render_page(text: str, path: str, nav: dict) -> str:
    text = apply_nav(text, path, nav)
    text = apply_footer(text, path, nav)
    text = apply_brand(text)
    text = apply_icons(text)
    text = apply_tone(text)
    return ensure_nav_js(text)


def chrome_ok(text: str, path: str, nav: dict) -> list[str]:
    problems = []
    want_nav = render_nav(path, nav)
    want_foot = render_footer(path, nav)
    got_nav = NAV_BLOCK_RE.search(text)
    got_foot = FOOT_BLOCK_RE.search(text)
    if not got_nav:
        problems.append("missing nav chrome markers")
    elif got_nav.group(0) != want_nav:
        problems.append("nav chrome drift")
    if not got_foot:
        problems.append("missing footer chrome markers")
    elif got_foot.group(0) != want_foot:
        problems.append("footer chrome drift")
    if text.count("<footer") != 1 or 'class="pr-footer"' not in text:
        problems.append("missing unified pr-footer")
    main_end = text.rfind("</main>")
    foot_at = text.find("<footer")
    if main_end != -1 and foot_at != -1 and foot_at < main_end:
        problems.append("footer is not after main")
    if not NAV_JS_RE.search(text):
        problems.append("missing /js/nav.js")
    if apply_tone(text) != text:
        problems.append("theme toggle label drift")
    if BRAND_HEADER not in text:
        problems.append("missing light/dark header logo")
    if 'href="/favicon.ico"' not in text or 'href="/favicon-32x32.png"' not in text:
        problems.append("missing new favicon links")
    if "favicon.svg" in text or "favicon-32.png" in text:
        problems.append("old favicon links remain")
    if path != "/404.html":
        if f'content="{OG_IMAGE}"' not in text:
            problems.append("missing new og/twitter image")
        if "og-planeta-ruleta.jpg" in text or "og-saturn.jpg" in text:
            problems.append("old og image remains")
    if "logo-saturn.png" in text or "saturn-exact.png" in text:
        problems.append("old logo asset remains")
    return problems


def run(check: bool) -> int:
    nav = load_nav()
    drift = 0
    missing = 0
    for path, file in public_pages():
        if not file.is_file():
            print(f"missing {file.relative_to(ROOT)}", file=sys.stderr)
            missing += 1
            continue
        raw = file.read_text(encoding="utf-8")
        if check:
            problems = chrome_ok(raw, path, nav)
            if problems:
                drift += 1
                print(f"{path}: {', '.join(problems)}")
            continue
        new = render_page(raw, path, nav)
        if new != raw:
            file.write_text(new, encoding="utf-8")
            print(file.relative_to(ROOT))
    if check:
        if missing or drift:
            print(f"{drift} drifted, {missing} missing")
            return 1
        print(f"{len(public_pages())} pages match content/nav.json")
        return 0
    return 1 if missing else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if any public page chrome differs from nav.json")
    args = ap.parse_args(argv)
    return run(args.check)


if __name__ == "__main__":
    sys.exit(main())

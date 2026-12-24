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
    if path.startswith("/casinos/"):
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


def footer_link(item: dict) -> str:
    href = esc_attr(item["href"])
    label = esc_text(item["label"])
    attrs = [f'href="{href}"']
    if item.get("external"):
        attrs.append('target="_blank"')
        attrs.append('rel="noopener"')
    if item.get("cta") == "telegram":
        attrs.append('data-cta="telegram"')
        attrs.append('data-cta-location="footer"')
    return f'<a {" ".join(attrs)}>{label}</a>'


def footer_links_html(nav: dict, sep: str = " ·\n        ") -> str:
    return sep.join(footer_link(item) for item in nav["footer"])


def render_footer(path: str, nav: dict) -> str:
    links = footer_links_html(nav)
    if path == "/":
        body = f"""    <p class="foot-links">
        {links}
      </p>"""
    elif path.startswith("/casinos/"):
        body = f"""    <p class="foot-links">
      {footer_links_html(nav, " ·\n      ")}
    </p>"""
    else:
        body = f"""    {footer_links_html(nav, " ·\n    ")}"""
    return f"{FOOT_START}\n{body}\n    {FOOT_END}"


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
    if FOOT_BLOCK_RE.search(text):
        return FOOT_BLOCK_RE.sub(block, text, count=1)
    match = FOOTER_RE.search(text)
    if not match:
        raise SystemExit(f"{path}: no footer to update")
    footer = match.group(0)
    if path == "/":
        new_footer, n = re.subn(
            r'<p class="foot-links">.*?</p>',
            block,
            footer,
            count=1,
            flags=re.S,
        )
        if n != 1:
            raise SystemExit(f"{path}: homepage footer has no foot-links")
    elif path.startswith("/casinos/"):
        new_footer, n = re.subn(
            r'<p class="foot-links">.*?</p>',
            block
            + """
    <p class="foot-legal">
      +18 · no somos un casino · Una licencia offshore no es una licencia local de tu país. · <a href="mailto:planetaruleta@protonmail.com">planetaruleta@protonmail.com</a> · <a href="https://www.planetaruleta.com/">planetaruleta.com</a><br />
      Planeta Ruleta © <span data-year></span>
    </p>""",
            footer,
            count=1,
            flags=re.S,
        )
        if n != 1:
            raise SystemExit(f"{path}: casino footer has no foot-links")
    else:
        open_tag = re.match(r"<footer\b[^>]*>", footer)
        if not open_tag:
            raise SystemExit(f"{path}: could not rewrite footer")
        new_footer = (
            open_tag.group(0)
            + "\n    "
            + block
            + """
    <br />
    +18 · no somos un casino · <a href="https://www.planetaruleta.com/">planetaruleta.com</a><br />
    Planeta Ruleta © <span data-year></span>
  </footer>"""
        )
        n = 1
        if n != 1:
            raise SystemExit(f"{path}: could not rewrite footer")
    return text[: match.start()] + new_footer + text[match.end() :]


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


def render_page(text: str, path: str, nav: dict) -> str:
    text = apply_nav(text, path, nav)
    text = apply_footer(text, path, nav)
    text = apply_brand(text)
    text = apply_icons(text)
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
    if not NAV_JS_RE.search(text):
        problems.append("missing /js/nav.js")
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

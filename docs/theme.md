# Theme: navy and paper

A page opts in when it is migrated. Both themes come with a toggle.

## Files
| File | What it is |
|---|---|
| `css/theme.css` | Tokens for navy and paper, the Saturn mark as an ink-coloured mask, the toggle button |
| `js/theme-init.js` | A few lines that set `data-theme` before first paint. Inline them in `<head>` |
| `js/theme.js` | Adds the toggle to the header, saves the choice, keeps `theme-color` in step. Load with `defer` |
| `assets/saturn-mask.png` | The Saturn mark as an alpha mask (made from `assets/saturn-exact.png`) |
| `docs/theme-demo.html` | Local demo of every token. `docs/` is excluded from the site in `_config.yml`, so it is not published |
| `docs/theme-check-log.md` | Output of every local check |

## How a page opts in
In `<head>`, in this order:
```html
<meta name="color-scheme" content="dark light" />
<meta name="theme-color" content="#0b1520" />
<script>/* the code of js/theme-init.js below its leading comment */</script>
<link rel="stylesheet" href="/css/fonts.css" />
<link rel="stylesheet" href="/css/brand.css" />
<link rel="stylesheet" href="/css/theme.css" />
```
Before `</body>`: `<script src="/js/theme.js" defer></script>`.

The page's own CSS then reads the tokens instead of hard-coded colours.

| Token | navy | paper |
|---|---|---|
| `--pr-bg` | #0b1520 | #f4f0e7 |
| `--pr-ink` | #ebe6da | #0b1520 |
| `--pr-muted` | #8f98a6 | #505a68 |
| `--pr-link` | #d8935f | #8f4a19 |
| `--pr-line` | #243040 | #d9d2c3 |
| `--pr-frame-1/2/3` | #1b2a39 / #15303a / #35271f | #e6dcc6 / #d2e1dc / #efd5c1 |

Paper link and muted text are darker than #a2551f and #586270, which reach only 3.9 to 4.0:1 (links) and 4.4:1 (muted text) on the tinted frames. These values give at least 4.7:1 for links and for muted text on every frame, both themes.

## Behaviour
1. A saved choice wins (`localStorage` key `pr-theme`, value `navy` or `paper`, written only when the visitor clicks the toggle). No cookie. This code sends nothing.
2. Otherwise navy, whatever the device setting is.
3. A bad saved value, or storage that is blocked, also gives navy.
4. With JavaScript off the page is navy.
5. A change in the device setting does not change the theme.

**First visit.** A visitor with no saved choice sees navy, whatever the device setting is. Once the visitor uses the toggle, the saved choice wins. This is the `follow = false` switch in the inline copy of `js/theme-init.js`, which `js/theme.js` honours through `data-pr-follow`; the device-following media query is removed from `css/theme.css`.

## Guard while pages migrate
Only pages that load these files follow the saved choice. Every other page stays as it is today, so a visitor never meets a half-themed page. After the last page migrates nothing else is needed.

## Privacy
A page that loads `js/theme.js` writes one key, `pr-theme`, to `localStorage`, and only when the visitor clicks the toggle. Loading the page writes nothing.

## Checked locally (Chrome, 390 px, `python3 -m http.server`)
43 checks in three suites, all pass; the output of every check is in `docs/theme-check-log.md`.
- Behaviour, 22: dark and light devices both give navy, saved choice beats the device both ways, bad value ignored, no `matchMedia` gives navy, blocked `localStorage` raises no error and the toggle still works, JavaScript off gives navy, a device change does not change the theme, `data-theme` is already set when `<body>` first appears, the toggle is 44 x 44 px and works from the keyboard, and there is no sideways scroll.
- Device switch, 15: with `follow = false`, dark, light and no-preference devices all start on navy, a device change or a storage event does not flip the page, the toggle saves paper, and the saved choice wins on reload.
- Storage, 6: loading writes nothing (no `localStorage` key, no cookie, no `sessionStorage`), a click writes only `pr-theme`, and there are no external requests.

Screenshots: `docs/theme-screenshots/`.

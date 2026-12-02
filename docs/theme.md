# Theme: navy and paper

Status: PR 1 of the redesign. These files are not loaded by any page yet. A page opts in when it is migrated (PR 3 is the first). Approved by Aviv on 2 Dec 2026 (both themes with a toggle; navy is the default).

## Files
| File | What it is |
|---|---|
| `css/theme.css` | Tokens for navy (default) and paper, the Saturn mark as an ink-coloured mask, the toggle button |
| `js/theme-init.js` | Eight lines that set `data-theme` before first paint. Inline them in `<head>` |
| `js/theme.js` | Adds the toggle to the header, saves the choice, keeps `theme-color` in step. Load with `defer` |
| `assets/saturn-mask.png` | The Saturn mark as an alpha mask (made from `assets/saturn-exact.png`) |
| `docs/theme-demo.html` | Local demo of every token. `docs/` is excluded from the site in `_config.yml`, so it is not published |

## How a page opts in
In `<head>`, in this order:
```html
<meta name="color-scheme" content="dark light" />
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0b1520" />
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f4f0e7" />
<script>/* the code of js/theme-init.js, as is */</script>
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

Paper link and muted text are slightly darker than in the approved mockups (#a2551f and #586270). With the mockup values, links on the tinted frames were 3.9 to 4.0:1 and muted text on the third frame was 4.4:1. These values give at least 4.7:1 for links and 5.0:1 for muted text on every frame, both themes.

## Behaviour
1. A saved choice wins (`localStorage` key `pr-theme`, value `navy` or `paper`, written only when the visitor clicks the toggle). No cookie. Nothing is sent anywhere.
2. Otherwise the device decides: a device that reports dark gets navy, light gets paper.
3. Otherwise (no `matchMedia`, storage blocked, bad value) navy.
4. With JavaScript off, the same device rule applies through a CSS media query.
5. While there is no saved choice the page follows the device if it changes.

**One thing to know about "navy when the device has no preference".** Browsers only report `light` or `dark`. A device with no preference reports `light`, so it gets paper, the same as a device set to light. Navy is the fallback only when the browser reports nothing. To start every first-time visitor on navy, set `follow = false` in `js/theme-init.js` and change the media-query block in `css/theme.css`; the saved choice and the toggle keep working either way.

## Guard while pages migrate
Only pages that load these files follow the saved choice. Every other page stays as it is today, so a visitor never meets a half-themed page. After the last page migrates (PR 9) nothing else is needed.

## Privacy
Once a page loads `js/theme.js` it writes one key to `localStorage`. The line on `/privacidad/` ships with PR 3 (Ed&Comp ruling 2 Dec 2026, section 3.2).

## Checked locally (Chrome, 390 px, `python3 -m http.server`)
22 checks, all pass: dark device gives navy, light device gives paper, saved choice beats the device both ways, bad value ignored, no `matchMedia` gives navy, blocked `localStorage` raises no error and the toggle still works, JavaScript off follows the device, the page follows a device change, `data-theme` is already set when `<body>` first appears, the toggle is 44 x 44 px and works from the keyboard, and there is no sideways scroll. Screenshots: `docs/theme-screenshots/`.

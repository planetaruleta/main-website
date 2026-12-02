# Theme check log

Run 2 Dec 2026, headless Chrome 390 px, `python3 -m http.server` at the repo root, page `docs/theme-demo.html`, with `follow = false` (the value that ships) and `<meta name="color-scheme" content="dark">`. Three suites, 43 checks, all pass. Each line below is the output of one check.

## Behaviour (22 / 22 passed)
```
PASS device dark -> navy
PASS device dark: toggle present, label set Cambiar a tema claro
PASS device dark: theme-color metas collapsed to one value
PASS device dark: click flips to paper and saves
PASS device dark: saved choice survives reload paper
PASS device light -> navy
PASS device light: toggle present, label set Cambiar a tema claro
PASS device light: theme-color metas collapsed to one value
PASS device light: click flips to paper and saves
PASS device light: saved choice survives reload paper
PASS saved paper beats device dark paper
PASS saved navy beats device light navy
PASS invalid saved value ignored (dark device -> navy) navy
PASS no matchMedia -> navy navy
PASS localStorage blocked: no page error, toggle still flips
PASS JS off, device dark: page background (11, 21, 32) (11, 21, 32)
PASS JS off, device light: page background (11, 21, 32) (11, 21, 32)
PASS device switches dark->light with no saved choice: page stays navy navy
PASS theme attribute already set when <body> first appears (no flash, light device -> navy) navy
PASS toggle touch target at least 44x44
PASS toggle reachable by keyboard and works with Enter theme-toggle paper
PASS no sideways scroll at 390px
22 / 22 passed
```

## Device-switch (15 / 15)
```
PASS follow=false, device dark: first visit navy
PASS follow=false, device dark: device change does not flip
PASS follow=false, device dark: storage event does not flip
PASS follow=false, device dark: toggle to paper saves
PASS follow=false, device dark: saved paper wins on reload
PASS follow=false, device light: first visit navy
PASS follow=false, device light: device change does not flip
PASS follow=false, device light: storage event does not flip
PASS follow=false, device light: toggle to paper saves
PASS follow=false, device light: saved paper wins on reload
PASS follow=false, device no-preference: first visit navy
PASS follow=false, device no-preference: device change does not flip
PASS follow=false, device no-preference: storage event does not flip
PASS follow=false, device no-preference: toggle to paper saves
PASS follow=false, device no-preference: saved paper wins on reload
15 / 15
```

## Storage (6 / 6)
```
PASS dark: load writes nothing
PASS dark: click writes only pr-theme
PASS dark: no external requests
PASS light: load writes nothing
PASS light: click writes only pr-theme
PASS light: no external requests
6 / 6
```


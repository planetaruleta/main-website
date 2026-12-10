# Draft check, mint newspaper and hubs (9 Dec 2026)

This branch is a draft for review. It is not approved to merge.

## Pattern

Every public page loads the mint ground `#D5E9DE` (text `#10241F`) and the optional eucalyptus switch `#1F4A43`. The switch reads only `pr-tono-v5`, written when someone uses it. A saved `pr-theme` or `pr-tono-v3` does not override mint. The masthead wordmark measures 80px at 1280 and 40.6px at 390. The homepage H1 stays the visible slogan "El mundo de los casinos, sin rodeos." There is no roulette image and no page-level sideways scroll at 390.

## Shipped content kept

Titles, canonicals, descriptions, Open Graph and `dateModified` on existing pages were not rewritten. Spotify (`Ganarle a la Casa en Spotify`, the same show URL) stays in every footer. Homepage Novedades still leads with progresiones (2 Dec 2026) and then 25, 23 and 22 Nov. The six fichas keep their sections, including Juegos y jackpots, Comparación declarada, Señales observadas and Otros en la mesa. Mesa keeps the long comparison. Guides keep their bodies. Calculators still run at `/guias/calculadora-rollover-bono/` and `/guias/calculadora-rakeback-cashback/`. The Brazil warning (25 nov 2026, MP 1.394/2026) stays on the pages that shipped it, and Brazil stays in the accepted-country sentence on Duelbits. It was removed from the Colombia page with the unsourced country buckets. `robots.txt` is unchanged and still allows the AI crawlers. No `noindex` was added.

The footer and the Telegram band keep the live strings: Cómo funciona, FAQ, and "El dato queda en la página. El aviso, en el canal." The homepage band was already "El sitio no reemplaza al canal." and was left as shipped.

One curly apostrophe inside a quoted English sentence on the Cloudbet ficha was already on main. This draft did not add guillemets, curly quotes, em dashes, or the public word juice.

## New URLs

| URL | Visible date, `dateModified` and `lastmod` | What was left out |
|---|---|---|
| `/retiros/` | Publish day, from a logged whole-page re-read ("Revisado el") | Nothing |
| `/seguridad/` | Publish day, from a logged whole-page re-read ("Revisado el") | "Dominios oficiales por casino" and "Soporte falso en Telegram" (placeholder, no published answer) |
| `/calculadoras/` | Publish day, from a logged whole-page re-read ("Revisado el") | Nothing moved; the tools stay on their `/guias/` URLs |
| `/guias/rainbet-por-pais/` | Publish day, from a logged whole-page re-read ("Revisado el"). The page now covers Colombia. | No play button. The standing line does not repeat +18 |

The menu Mesa, Retiros, Seguridad, Señales, Guías, Calculadoras is the principal nav on all 38 public pages. Cómo funciona, Sobre and FAQ stay in the footer.

Rainbet en Colombia does not decide whether Rainbet is legal where you live. AstroPay in Colombia is described as a payment method, not a licence, matching the ficha. The unsourced country buckets and the Argentina sentence were removed. The page now covers Colombia, with the Coljuegos source line for Boletín No. 030 (6 Aug 2026) and the figure 58.916. The page does not say Rainbet is licensed, legal or available in Colombia.

## Wording and openings (follow-up)

- `/mesa/` visible H1 is now "Seis casinos, lo que declaran". Title, meta description, canonical, Open Graph and JSON-LD names were not edited. The two lead paragraphs stay word for word. The right-rail status line is "Seis operadores · Sin puntaje · Afiliado no activo" (same facts, natural order).
- `/guias/retiro-pendiente-en-revision/`: the existing answer that starts "Un retiro pendiente o en revisión suele significar..." and the four-item checklist now sit directly under the H1 and the review line. The long lead that starts "Depositar suele tardar segundos" follows them. No sentence was removed.
- Every other guide already opened with its answer or with a "Respuesta corta". Their order was left as shipped.
- Four guides still had an existing "Lo corto" list under the longer intro. That heading and its list now sit directly after the H1 and the small review line. The longer intro follows. No sentence was rewritten or removed. Titles, canonicals, descriptions, dates and schema were not edited. Each of these guides, and the retiro-pendiente guide, also repeats its existing standing line directly under the review line.
  - `/guias/pagar-para-retirar-bono-falso/`
  - `/guias/rainbet-que-se-puede-verificar/`
  - `/guias/retiros-metodos-locales/`
  - `/guias/sistema-paroli-ruleta/`
- `/seguridad/` adds a second published row, using the title and description already on `/guias/`: "Rainbet: qué se puede verificar y qué no", linking to `/guias/rainbet-que-se-puede-verificar/`. The row says "Revisada el 10 nov 2026", the date already visible on that guide. The unpublished proposals "Dominios oficiales por casino" and "Soporte falso en Telegram" were not added.
- Homepage: Novedades stays first. The community paragraph, the channel button and the "2 dominios" signal stay, laid out as one full-width row. The later homepage sections were not replaced.

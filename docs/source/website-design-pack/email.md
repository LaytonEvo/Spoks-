# Email

How a campaign or flow email should look. See the `EmailLayout` component for a complete example to copy.

## Frame

- Body is 600px wide and centred, on a white ground. Use `evo-surface` (#f3f5f4) outside the body so the email reads as a page.
- Inner padding is 24px on phones and 40px on desktop.
- One column. Two-up product rows are fine on desktop and stack on phones.
- Use solid hex values from the tokens. Email clients ignore CSS variables.

## Order of blocks

1. **Header.** The dark wordmark PNG (`assets/Logos/evolution-golf-logo.png`) on white, 200 to 240px wide, linked to the home page. Or, for a compact header, the EG mark beside "Evolution Golf" in the display face.
2. **Headline.** Display face at 750, 32 to 40px, `evo-ink`, two lines at most. One line of lead text under it.
3. **Hero.** A product cut-out on an `evo-surface` panel with 20px corners, or one natural photo. Text never goes on top of the image.
4. **Primary button.** A green pill: `evo-green` background, white bold text 16px, 48px tall, 24px side padding. One primary button per email.
5. **Products.** Use the `ProductCard` pattern: image tile, brand (13px bold, `evo-text`), name (18px display), price (20px display), and a stock line in green.
6. **Green band.** At most one per email, for the offer or membership message. White text, a fern headline figure and a white pill button.
7. **Footer.** `evo-green-dark` band with white text. Include contact (0330 122 7089 · help@evolutiongolf.co.uk), social links (@evolutiongolfuk), "Free UK delivery over £50", the address (Unit 3 Parvaneh Park, Embankment Way, Ringwood, Hampshire BH24 1WL) and the unsubscribe link.

## Type in email

- Load the Google Fonts "Schibsted Grotesk" (700, 800) and "Atkinson Hyperlegible" (400, 700) with a `<link>`. Apple Mail and iOS show them. Gmail and Outlook fall back.
- Always declare the fallback stack: `'Schibsted Grotesk', Arial, Helvetica, sans-serif` and `'Atkinson Hyperlegible', Arial, Helvetica, sans-serif`. Make sure the email still looks right in Arial.
- Minimum text size is 14px, and body text is 16px.
- Use sentence case and no all-caps preheaders.

## Buttons

- Build buttons as bulletproof table cells with `border-radius: 999px`. Outlook shows square corners, which is acceptable.
- On white: green fill and white text. On green: white fill and green text, or a fern 1.5px outline with white text.
- Button labels say the action: "Shop trolleys", "Book a fitting", "Join for £36 a year".

## Dark mode

- Some clients invert colours. Keep the green bands solid green (they survive inversion well). Don't place the dark wordmark on a transparent background in the dark-mode header: use the white wordmark or the EG mark tile instead.

## Subject lines and preheaders

- Use sentence case, a plain benefit and the product's exact name. No emoji, no ALL CAPS and no fake urgency.
- Good: "The Motocaddy M5 GPS is back in stock". Bad: "🔥 HUGE trolley deals inside!!!"
- The preheader adds the second fact, e.g. "Free UK delivery over £50, fitted advice from Ringwood."

## Checks before handing over

- Every price, spec and stock claim matches the live product page today.
- All links go to evolutiongolf.co.uk paths that exist.
- Every image has alt text describing it, e.g. "Motocaddy M5 GPS DHC trolley in black".
- Text contrast passes on every colour pair. See the README for pairs that pass.

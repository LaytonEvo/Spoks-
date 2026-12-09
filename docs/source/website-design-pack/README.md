# Evolution Golf

The design of the 2026 Evolution Golf website (evolutiongolf.co.uk), written down so that emails, social posts and anything else we make look and sound like the site. Every value here is copied from the live site's code. If this system and the site ever disagree, the site wins: say so and ask.

Evolution Golf is an independent golf shop and fitting studio in Ringwood, Hampshire, selling clubs, trolleys, bags and accessories across the UK.

**Agents: read this page first, then `email.md` or `social.md` for your channel.** Use the colour and type tokens by name. Don't invent new colours, fonts or claims.

## The look in one paragraph

White pages, one deep green and plenty of air. Product photos sit as cut-outs on pale mist tiles with big 20px corners. Headlines are tight and heavy (Schibsted Grotesk at weight 750 with negative tracking). Body copy is Atkinson Hyperlegible, chosen for legibility. Every button is a pill. When we want weight, a full-width green band carries white text and a fern-green accent. No gradients, no drop shadows, no stock-photo filters, no emoji.

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| `evo-green` | #0a3a28 | The brand. Buttons, links, bands, the EG mark. |
| `evo-green-dark` | #072a1d | Hover and pressed; footer. |
| `evo-fern` | #a7e3c3 | Accent **on green only**: big numbers, kickers, outline buttons. |
| `evo-ink` | #16201b | Headings and body text. |
| `evo-text` | #56605b | Secondary text and small print. |
| `evo-border` | #e3e8e5 | Hairlines and outlines. |
| `evo-surface` | #f3f5f4 | Mist panels and product image tiles. |
| `evo-white` | #ffffff | Ground; text on green. |
| `evo-sale` | #d0021b | Sale prices only. |
| `evo-low-stock` | #b00020 | Low-stock warnings only. |
| `evo-star` | #ffbd00 | Review stars only. |

Rules:

- **Proportion.** Roughly 70% white or surface, 20% green, 10% ink and photography. Green is a band or a button, never a tint wash.
- **Fern never sits on white.** It is 1.4:1 there and disappears. On green it is 9:1.
- **Red means sale.** Don't use `evo-sale` for urgency, headlines or decoration.
- **Text pairs that pass:** ink on white (16:1), text-grey on white (6.4:1), green on white (12.7:1), white on green (12.7:1), fern on green (9:1).

## Type

- **Display: Schibsted Grotesk**, weight 750 (use 700 or 800 where 750 isn't available), letter-spacing -0.02em to -0.04em, line height about 1.05. It's used for headlines, product names, prices and every number.
- **Text: Atkinson Hyperlegible**, 400 and 700. It's used for body copy, labels and buttons.
- Both are free Google Fonts. Fallback: Arial, Helvetica, sans-serif.
- Prices and figures always use the display face. Atkinson's slashed zero reads oddly in "£949.00".
- Sentence case everywhere: headings, buttons and labels. Never all caps, and no tracked-out small capitals.

| Style | Size / line height | Use |
| --- | --- | --- |
| big-number | 104 / 0.95, fern on green | One figure, e.g. "£36" |
| hero | 64 / 1.03 (34 on phone) | Headline |
| section | 44 / 1.08 (28 on phone) | Section heading |
| card-title | 20 / 1.2 | Tile headings |
| product-title | 18 / 1.2 | Product names |
| price | 20, display face | Prices |
| lead | 18 / 1.45 | Intro line |
| body | 16 / 1.5 | Running text |
| label | 14 bold | Stock line, arrow links |
| meta | 13 bold, text-grey | Brand above product name |

## Shape and space

- Corners: 20px (`radius-lg`) on tiles and panels, pills (`radius-pill`) on buttons, labels and chips, and 9px on the EG mark.
- Spacing steps: 4, 8, 12, 16, 20, 24, 40, 56. Sections breathe, with 56px above and below a band.
- Touch targets are at least 44px tall, and large buttons on green are 52px.
- No shadows, except the stacked card in the membership illustration.

## Logo

- **The EG mark** is the primary sign: the letters "EG" in white Schibsted Grotesk 700 on a 34px `evo-green` square with 9px corners. Use it as the avatar, the favicon-style sign-off, and the corner mark on social posts. See the `Mark` component.
- **The wordmark PNGs** (`assets/Logos`) are the older full logo, "EVOLUTIONGOLF" with the EG monogram. They come in dark (for white grounds) and white (for green grounds). Use them where the full name must appear as a logo, such as an email header. Don't recolour, stretch or redraw them.
- Clear space around either equals the height of the "E".

## Imagery

- **Product shots:** use the cut-out from the product page on an `evo-surface` tile with 20px corners, contained not cropped, about 10px of padding. On the site the image uses `mix-blend-mode: multiply` so white backgrounds melt into the mist.
- **Lifestyle and course photos:** natural colour, no filters or overlays. If text must sit on a photo, put it on a solid green band beside or below the photo, not over it.
- **Illustration:** the flat hole illustration (`assets/Illustration`) is the only illustration in use, for "help choosing" and fitting stories.
- **Icons:** thin line icons at 12 to 24px, coloured `evo-green` (or white on green). Never emoji.

## Voice

Plain, warm and expert, like a good shop assistant who knows the kit. British English: colour, centre, personalise, "trolley" not "cart", "bag" for the basket.

- Lead with what the golfer gets: "Fitted in Ringwood, delivered across the UK."
- Short sentences. One idea per line. No slogans, puns stacked on puns, or exclamation marks in headlines.
- Name the product and model exactly as the site does ("Motocaddy M5 GPS DHC", not "the M5").
- Buttons say what happens: "Shop trolleys", "Book a fitting", "Join for £36 a year". Avoid "Click here" and "Learn more".
- No em-dash asides in headlines.

### Facts you may use (as on the site, 9 Dec 2026)

- **Delivery:** "Free UK delivery over £50". Standard delivery takes 3 to 5 working days. The order cut-off for same-day dispatch is 1pm (the site says "Order by 1pm, Monday to Thursday"; Friday differs). Quote delivery prices only from the site's delivery page.
- **Membership:** there's a free plan with portal access and loyalty points. Annual membership is £36 a year and gives 10% off your first order, then 10% off one order every month.
- **Contact:** 0330 122 7089 · help@evolutiongolf.co.uk · Unit 3 Parvaneh Park, Embankment Way, Ringwood, Hampshire BH24 1WL
- **Social:** @evolutiongolfuk on Facebook, Instagram and YouTube.
- **Fitting:** custom fitting at our Ringwood studio.

### Never invent

Prices, discounts, specs, stock levels, reviews or star ratings, quotes, delivery dates or promises, warranty terms, "best" or "cheapest" claims. If a fact isn't on the live product page or in the list above, leave it out or ask. Copy prices exactly from the product page on the day of sending, and remember a sale price can end.

## Components here

- `Mark`: the EG sign
- `Button`: pills
- `Label`: pills on images and stock lines
- `ProductCard`: how a product is always shown
- `GreenBand`: the loud moment
- `EmailLayout`: a complete 600px campaign
- `SocialPost`: square, portrait and story layouts

Each has a live preview and a short guide.

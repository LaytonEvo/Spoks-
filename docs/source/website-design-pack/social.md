# Social

How posts on Instagram, Facebook and YouTube should look. See the `SocialPost` component for the three layouts drawn at scale.

## Sizes

| Format | Pixels | Safe area |
| --- | --- | --- |
| Square post | 1080 × 1080 | 64px margin |
| Portrait post (preferred on Instagram) | 1080 × 1350 | 64px margin |
| Story / Reel cover | 1080 × 1920 | keep text between 250px from the top and 340px from the bottom |
| YouTube thumbnail | 1280 × 720 | keep the bottom-right 200 × 80 clear (timestamp) |

## Three layouts, nothing else

1. **Product.** White ground. The product cut-out sits on an `evo-surface` tile with 48px corners (20px scaled up), filling about 60% of the frame. Below the tile go the brand (meta style, `evo-text`), the product name (display 750, `evo-ink`) and the price (display, `evo-ink`, or `evo-sale` plus the struck-through regular price when on sale). The EG mark sits in the top-left corner.
2. **Statement.** Full-bleed `evo-green`. Optionally one short kicker in fern, then the headline in white at display 750 (96 to 140px on 1080 wide), then one line of supporting text in white. Use it for offers, membership, opening times and news. A single big figure (e.g. "£36") goes in fern.
3. **Photo.** One natural photo filling the top two thirds, with a solid green band below holding the headline in white. Never set text over the photo or use gradient scrims.

## Rules

- At most 8 words of headline on the image. The rest goes in the caption.
- Use one EG mark per image, top-left, 96px on 1080 wide. Don't add the wordmark as well.
- No emoji in images, and at most two in a caption.
- Use sentence case and no hashtag walls (three relevant hashtags at most, at the end).
- Colours come only from the tokens, and fern only on green.
- Every price, spec and claim must match the live site on the day of posting. No invented reviews, quotes or "best ever" claims.
- Captions follow the voice in the README: plain, warm and expert, in British English. End with one clear action and a link, e.g. "Shop the range at evolutiongolf.co.uk".

# Build log

## 29 Sep 2026 · EG · F3 Checkout abandonment · Trolleys (draft)

- Flow **UXsJ3d**, status **draft**: https://www.klaviyo.com/flow/UXsJ3d/edit (created via Windsor `create_flow`, account SiyYRR).
- Master templates (design B, "What we have now" images, trade-in panel left out, membership image left out pending rights):
  E1 `Sc4LsT` · E2 `VC22MY` · E2m `W3wixR` · E3 `VjRZzQ`. Klaviyo copied them into the flow's own messages
  (E1 RUYKhu, E2m WFfmci, E2 W4eizF, E3 SnKhdj / X8ZT89), so edits to the masters don't flow through.
- Render-tested E1 in Klaviyo: Motocaddy basket shows warranty row + warranty preheader; PowaKaddy basket hides both; YouTube link urlencodes.
- First create attempt rejected: `existence/exists` on MemberTier. Accepted: `{"type":"existence","operator":"is-set"}`.
- Trigger: Checkout Started, 18 trolley collections (batteries/chargers excluded), $value ≥ 30. Flow filter: no order since start, no bounce 30d.

### To set in the Klaviyo editor (Windsor can't)
1. Timing: E2 delay "1 day, then 09:30"; SMS "1 day, then 18:00"; E3 "1 day, then 09:30" (both branches).
2. Re-entry: 7 days (not set by the API).
3. Message names: Email #1 → F3 Trolleys E1 – Basket saved; #2 → E2m – Member; #3 → E2 – How to be sure it's the right one; #4/#5 → E3 – Want a second opinion?; Text #1/#2 → F3 SMS 1 – Day 2.
4. Preview text: blank on every message (the templates carry a hidden preheader, but fill the field to be safe).
5. UTM tracking: off on every message; the pack says on for marketing.
6. SMS: "Add company name" is on AND the body starts "Evolution Golf:" → remove one. "Add opt-out language" is **off** → switch on.
7. Pack step "update profile in_abandon_flow" is not in the flow (Windsor can't add it); optional belt-and-braces only.

### Clean-up for Layton (I don't delete)
- Old test templates from the first attempt: THeprK, WqkQJ7, WS7nDW, Sf6hhp.

## 30 Sep 2026: tag check for the fixes feature
- Created test template `S7gn6z` "EG · TEST tag check (delete me)" (not used by any flow) to confirm tags render:
  `{% unsubscribe_link %}` and `{% manage_preferences_link %}` work as link addresses; `{% unsubscribe_url %}` does not.
  **Layton: please delete S7gn6z** along with the older test templates.
- 30 Sep: Klaviyo PATCH /templates on a flow-message template returns 404 "does not exist" (tested with a no-op name change on
  our own draft F3 template RUYKhu; also XhSB6r from the live checkout flow via the app). Reads work. Nothing was changed.
  The Fixes page now groups findings per flow as Klaviyo-editor to-dos and verifies them on rescan.

## 1 Oct 2026 · EG · F1 Welcome (draft, two groups)
- Flow **TQe2j4**, status **draft**: https://www.klaviyo.com/flow/TQe2j4/edit (Windsor `create_flow`, account SiyYRR). Definition: `klaviyo/flows/f1-welcome.json`.
- Trigger: added to list "1.0 Main Mailing List" (`Tzck9t`, double opt-in). Flow filters: no order ever, no order since start,
  no bounce in 30 days, **no checkout started since start** (see deviations).
- Steps: split "MemberTier is set" → members leave (they belong in F2) · E1 Welcome (membership) · 1 hour · SMS 1 · 1 day ·
  split "Viewed Product in last 7 days in a trolley/club/used-club category" → E2 Hardware / E2 Everything else ·
  2 days · E3 from Alex · 3 days · E4 Two ways to pay less.
- Master templates (design B, new icons, no heroes yet): E1 `WN9f7w` · E2 Hardware `S6QTqu` · E2 Everything else `VbNCj7` ·
  E3 `RbNzzb` · E4 `W9VWmE`. Klaviyo copied them into the flow (SvyEJq, U8J3y7, UF7PPk, Sb3DkQ/TksueG, TfPdTi/VACTF2).
  Klaviyo stripped the Google Fonts link on save, so emails use Georgia/Arial (Gmail ignores web fonts anyway).
- Icons: 14 PNGs from the Astra library imported into the Klaviyo image library as "EG icon · …" (URLs in `klaviyo/design/f1/icons.json`).
- API findings: `{"type":"existence","operator":"is-not-set"}` is rejected (so members are split out as the first step);
  event-property filters on a list field need `{"type":"string","operator":"contains"}` — `"type":"list"` is rejected.
  Viewed Product's collection field is `Categories` (not `Collections`).

### Deviations from the pack (tell Layton)
1. Two E2 versions (Hardware / Everything else) instead of four (Layton, 1 Oct).
2. E1 is the new membership email, not the current 5% one. The current E1 (VBjCqp) still advertises the old Clubhouse offer
   (15% off, £19.99/month); public codes are also outside the guardrails. Layton can swap it back in the editor.
3. Pack "abandonment check → wait 2 days" replaced by "started checkout → leave the flow": Klaviyo branches can't rejoin,
   so a wait-and-continue at three points would need 16 copies of the tail.
4. No click-to-choose interest links (unverified link actions); E2 routes on browsing instead. No `welcome_complete` update step (Windsor can't).
5. Trade-in panel uses https://evolutiongolf.co.uk/pages/trade-in (found on the site); fitting and used-club links also from the site nav.

### To set in the Klaviyo editor
1. Timing: send E2 and E3 at 09:30 and E4 at 17:30 (add "then at" time to each wait, both branches).
2. Preview text: blank on all 7 emails; copy from `klaviyo/design/build_f1.py` EMAILS.
3. Message names: Email #1 E1 Welcome; #2 E2 Hardware; #3 E2 Everything else; #4/#5 E3 Ask us anything; #6/#7 E4 Two ways to pay less; Text #1 SMS 1 Welcome.
4. SMS: "Add company name" is on and the body starts "Evolution Golf:" → remove one; switch "Add opt-out language" on.
5. UTM tracking off on every message → switch on.
6. CONFIRM tokens: phone number (E3), wording for how used clubs are checked (E2 Hardware).
7. Re-entry: leave off (pack).
8. Category names in the Hardware split: check irons appear under "Golf Clubs" (no separate irons collection was confirmed).

## 1 Oct 2026 · Drafts page, F1 v2, F2 (two drafts)
- Layton approved (1 Oct) the dashboard creating new drafts after approval on its new **Drafts** page ("New flows to approve").
  Packs: `dashboard/app/drafts/{f1-welcome-v2,f2-free,f2-annual}.json`, built by `klaviyo/build_packs.py` from the email builders.
- Layton's answers: £36 members are tagged `MemberTier = AnnualMember`; returns start from a request form in the member portal;
  the prize draw is automatic and drawn at the start of each month for the month before. The £19.95 basket pop-up is in the site
  code but not visible (no action).
- **F1 v2** (pack `f1-welcome-v2`): fixes "Welcome, there.", "Free delivery over £50" (site banner), phone 0330 122 7089 (site header);
  adds preview text, message names, send times (09:30 / 17:30), UTM tracking, SMS opt-out wording on and company-name prefix off.
  Once created, Layton deletes the first draft **TQe2j4**.
- **F2** deviates from the pack's four tiers: the members page now sells Free (£0) and an Annual plan (£36/year).
  `EG · F2 Membership · Free` starts from the existing segment W3N8WF ("Free TIer Members", MemberTier contains "Free");
  3 emails, upgrade checks before E2/E3. `EG · F2 Membership · Annual` starts from a new segment "EG · Members · Annual"
  (MemberTier equals "AnnualMember"); 5 emails to day 335 (renewal reminder). Old Club/Pro/Annual tiers get nothing new.
- Untested against Klaviyo until the first approval: flow-create revision, segment triggers, and the extra settings.
  The app drops any optional setting Klaviyo refuses and lists it for the editor.
- 1 Oct: new look (Layton): website font Noto Sans Display, green accents, pale-green panels (no Fraunces/cream). F1 v3 pack added; F1 v2 (STnrqk, created 14:55, all settings accepted incl. send times) is frozen — delete it and TQe2j4 once v3 is created.
- 1 Oct: header now all-white logo (Klaviyo image 378081689), centred, 190px. Applied to F1 v3 and F2 packs (none created yet).
- 1 Oct: flow map published (now dashboard/app/flowmap.html, also the dashboard "Flow map" page → https://claude.ai/artifact/ET69bS6qbZM829pvLQXtcp). Checks: Added to Cart uniques Jun 441/Jul 565/Aug 185/Sep 136 vs Checkout Started 994/860/781 → cart tracking likely broken since Aug (F4/F5 held); Delivered Shipment ~47–59% of Placed Order, Fulfilled Order ~100% → F9 uses Fulfilled Order + 3d; back-in-stock sign-ups 0 Jul–Sep. F1 v3: added member split before E4.
- 1 Oct: F2 Annual (Layton): day-60 email widened to "Two months in"; monthly 10% reminder every 30 days, days 90–300 (8 sends, one template), renewal at day 335. Pack now 6 emails, 25 steps. Flow map added to the dashboard (/flow-map, sidebar "Flow map").
- 6 Oct: F1 copy review doc for Layton's feedback: https://claude.ai/code/artifact/e33d175e-e878-45b2-b205-ac7568626575 (Claude Docs, project e33d175e…, body node 4f86bbbd-35d9). Copy first, design after. Apply feedback in build_f1.py, rebuild F1 pack (v3 not yet created; if created, bump to v4).
- 6 Oct: F1 copy feedback (doc comments): E2 Hardware trade-in section → Klarna 'Spread the cost' (pay in 3, /pages/klarna); E1 membership headline leads with monthly 10%; E1 benefits: trade-in → monthly prize draw + 10% off member portal deals; E4 Way 1 leads with monthly 10%, Way 2 → member-only deals + monthly prize draw (no trade-in). Open: E2 Hardware member note still mentions trade-in bonus (asked).
- 6 Oct: E2 Hardware member note: trade-in → monthly 10% + member deals + prize draw. F1 now has no trade-in mentions.
- 6 Oct: photo briefs for F1 (W1 team/shop, W2 trolley on course, W3 shoes/weather, A1 Alex) with sizes (heroes 1200×720 shown at 600×360; Alex 240×240 shown as 76px circle). Dashboard draft pages: 'Photos needed' panel + 'Show photo spots' toggle on previews (pack photos_file per email).
- 6 Oct: F2 copy: trade-in de-emphasised per Layton's F1 steer (benefit lists → member deals; Free E3, Annual E1/E3 rows; day-60 'Two months in' now leads with monthly 10%, prize draw, member deals; trade-in one line). F2 photo spots: Free E1 reuses W1 (team), Annual E1 new M1 (member out playing).
- 6 Oct: copy docs — F2: https://claude.ai/code/artifact/08bb8a0b-ffe3-4ad5-ae11-3a48eea02700 (body eb396842-828f); F3 (new 2-group draft, not built yet): https://claude.ai/code/artifact/e9605082-60e3-48ae-83e0-4b7011c79bf3 (body bc3c220f-b02f). F3 photos: none new; product main photos must be badge-free (M1 DHC 'FREE GIFT'); A1 reused.
- 7 Oct: portal wording corrected (Layton): portal = instant daily deals + exclusive member deals; the 10% is site-wide, one order a month. Updated build_f1/build_f2, packs rebuilt (F1 v3, F2 Free, F2 Annual still not created), and the F1/F2/F3 copy docs. F2 Free 5% wording left as is pending Layton's answer (site-wide or portal only?).
- 7 Oct: **editorial redesign** (Layton's mockup + design prompt, saved in docs/source/). Shared code in build_f3_b.py / build_f1.py; rules in klaviyo/design/README.md; CLAUDE.md updated. All F1 v3, F2 Free and F2 Annual drafts regenerated (copy and logic unchanged except: icon lists → benefits tables with short descriptions; F1 E4 Way 2 button → text link (one primary per email); "free shipping over £10" → "free delivery over £10"; F1 E1 "look round" line → stone panel). Not converted cleanly: Trustpilot figures are one constant in the builder but static text inside each Klaviyo template (Klaviyo has no account-wide variable for this); Free tier "£30" delivery not re-confirmed; F1 v2 (created, frozen) and the legacy F3 design-B builder left as they were. F3 (2-group) not built yet, will use this system. Fraunces is back for headlines by Layton's choice (reverses 1 Oct).
- 7 Oct: E1 button A/B test (Layton): variant template e1b (button #006747 vs #0F3B2A) added to pack f1-welcome-v3, created with the pack on approval. Klaviyo's API can't add A/B tests to flows, so the test itself is set up in the flow editor (steps in the pack's 'after' list).
- 7 Oct: photos for F1 from Layton: W1 (course, E1 + F2 Free E1), W2 (Motocaddy trolley on links, E2 Hardware), W3 (shoes mid-swing, from the chat image, E2 Everything else), A1 (Alex, E3 signature). Cropped 1200×720 / 240×240, hosted in the Klaviyo library (images 380422550/569/578/604). M1 (F2 Annual E1) still needed.
- 7 Oct: M1 supplied (1024×338 panorama → 3:1 banner shown at 600×200 on F2 Annual E1; Klaviyo image 380432323). F2 icon row (Layton): Phosphor Light seal-percent / tag / trophy, 48px brand-green PNGs hosted in Klaviyo (380432339/348/378), one three-item row above the footer in F2 Free E2–E3 and Annual E2–E5 + monthly reminder (design rule: one row, never beside copy/buttons). Photo emails (Free E1, Annual E1) have no row.
- 7 Oct: F2 Annual E3 + E4 (Layton): per-row portal links replaced by one primary button 'Open my member portal' with a lead line ('Your 10% code is waiting'); prize draw row links to this month's prize (members page); E4 trade-in line removed. F2 now has no trade-in mention. F2 doc updated.
- 7 Oct: F2 Annual E3/E4 (Layton): Phosphor icons moved beside the matching section headings (10% / prize draw / daily deals); bottom icon row removed from those two. Recorded as an exception in klaviyo/design/README.md.
- 7 Oct: members' edition for all F2 emails (Layton): header logo | MEMBERS, eyebrows prefixed 'Members ·', footer 'You're receiving this as an Evolution Golf member.' + 'Manage my membership' (portal). shell(members=True) / footer(line, extra) in build_f3_b.py.
- 7 Oct: F2 Free E3 converted to icons beside section headings (returns arrow-u-up-left, trophy, tag, clock; new icons Klaviyo 380442467/472); bottom row removed. Members' edition already on all F2 emails; one-button rule already met elsewhere.
- 7 Oct: F2 Free E3 reordered (Layton): leads with 10% off one order every month (new section), then member-only deals, prize draw, early access, free returns last; preview text updated. F2 doc updated.
- 7 Oct: annual member card (Layton's artwork) flattened onto white, 640×430 shown at 320×215, Klaviyo image 380529477. Placed: F1 E1 + E4 (top of membership section, incl. E1 test B), F2 Free E2 (before 'What the £36 plan adds') + E3 (under intro), F2 Annual E1 (under the headline) + E5 (renewal). Never in Free welcome. F3 non-member E2 gets it when F3 is built.
- 7 Oct: small member card trial (Layton): 150px card beside the 'Your 10% code is waiting' line + button in F2 Annual E3 only (portal_cta(card=True)); stacks on phones. Roll out to the other follow-ups after Layton approves.
- 7 Oct: E3 card trial moved (Layton): 80px member card now sits beside the 'Members · One month in' eyebrow as a badge (intro(card=True)); removed from the closing button section.
- 7 Oct: member card badge approved (Layton) and rolled out to all Annual follow-ups: E2, E3, E4 and the monthly 10% reminder. E1 and E5 keep the large card; Free emails get none (annual card).
- 7 Oct: **F3 Checkout abandonment (two groups) built** as pack `f3-checkout` (7 emails, 27 steps), editorial design, Layton's defaults
  (no code; delivery days CONFIRM; E3 Everything else kept; £800 example trolley-only). Builder `klaviyo/design/build_f3.py`.
  Trigger Checkout Started $value ≥ 30; filter no order since start + no bounce 30d. 45 min → split on Checkout Started (last 1 day)
  Collections containing a trolley / club / used-club collection (names checked against Shopify + a live event) → Hardware (15 more
  min) / Everything else. Annual members (MemberTier = AnnualMember; Free members get the non-member path) get E2m (members' edition
  + card badge). Members on Everything else stop after the SMS (E3 there is a membership nudge). E2 Hardware: trolley checks / club
  fitting blocks via `{% if "…" in event.Collections %}`, fallback line when neither; tested with Django for trolley/clubs/shoes baskets.
  Deviations from the doc: one primary button per email (E2 non-member: membership button, basket as a link); SMS "no fees" →
  "interest-free"; E1 Hardware delivery "Free UK delivery on orders over £50" (+ CONFIRM on days). Dashboard: packs can carry
  `preview_file` (example basket) shown instead of the raw template; metric triggers labelled. Re-entry 7 days set in the editor.
- 7 Oct: **F3 restructured (Layton)**: paths are now annual members / non-members £300+ / non-members under £300 (split on Checkout Started
  $value ≥ 300 in the last day), all from E1 at 1 hour. £300+: membership 10% on this order shown next to the basket total (`event|lookup:'$value'`),
  never "pays for itself" (Layton: insinuate, don't claim). Under £300: Free membership's 5% off everything (Layton: Free 5% is site-wide);
  Free members see "your 5% can go on this" / the upgrade instead (`person|lookup:'MemberTier'`). Hardware/Everything-else paths removed;
  trolley checks, club fitting, Motocaddy warranty, YouTube link and size help are conditional sections. E3: Alex for £300+, last nudge under
  £300, none for members. Templates checked with Django (no brackets in conditions). No discount codes. Delivery-days CONFIRM removed (claim dropped).
  F2 Free updated for site-wide 5%; Free E2 maths now compares with Free (one £60 order a month covers £36). F2 + F3 docs updated.
- 7 Oct: confirmed (Layton): annual members don't keep Free's 5% on other orders. F2 Free E2 sum ('one £60 order a month covers the £36') stands as written.
- 7 Oct: F3 updated from Layton's edits in the v2 copy doc (https://claude.ai/code/artifact/f283f33b-3647-47cc-947e-0fb9ad3787b4): Good-to-know rows now Delivery / Returns (membership) / Paying for it / Right choice? (hardware only, talk to the team) / Price? (price match on request, everyone); warranty + YouTube rows removed; help line under trolley checks; clubs block leads with the team (fitting if near Ringwood); Alex E3 reworded; E3 under-£300 note lists Free benefits. Templates re-checked with Django.
- 7 Oct (Layton): Free members get standard free delivery over £50 (no Free-tier delivery benefit) → removed 'over £30' from F2 Free E1 (list + preview), F2 Free E2 sum (annual £10 vs £50), F3 Free box + E3 note; README updated. No Alex email for members (already so). Docs updated.
- 7 Oct: F9 copy doc (https://claude.ai/code/artifact/4bcfe548-99e6-4e11-a9ed-4164ef346c64). Layton: membership credit offer for non-members joining annual within 14 days of ORDER (store credit, added manually by the team); Free option highlighted, no credit for Free; accessories in Hardware E2 (collections golf-trolley-accessories, motocaddy-/powakaddy-golf-trolley-accessories, golf-grips, headcovers, golf-balls). Build plan: Placed Order in last 10 days → E1 with offer; reminder only if order in last 12 days. Open: POS sales, clubs review timing, Trustpilot link, battery/warranty facts, F10 early cross-sell.
- 7 Oct (Layton): F9 POS excluded; clubs review ~4 weeks after delivery (trolleys ~2); Trustpilot link https://uk.trustpilot.com/review/evolutiongolf.co.uk; F10 early cross-sell dropped. Motocaddy checked (own site via search; site blocked for fetch): trolley + charger 2-yr warranty, lithium battery extends to 5 yrs if registered within 45 days; charge after every round within 12h, unplug when full, charge 10–30°C on hard surface, winter store fully charged at room temp, max 2 months without charge. F9 E1/E2 rewritten to match; other brands 'check your manual' pending Layton.
- 7 Oct: PowaKaddy checked (own warranty leaflets via search): register trolley + battery within 30 days at powakaddy.com/my-powakaddy for the 5-year pro-rata battery scheme; unregistered lithium = 2 years. Added to F9 E1 (PowaKaddy orders); other brands 'check your manual'.
- 7 Oct: **F9 After delivery + review built** as pack `f9-after-delivery` (8 emails, 52 steps). Builder `klaviyo/design/build_f9.py`.
  Trigger Fulfilled Order (WJizp7) with Source Name ≠ pos (till sales out); no bounce 30d; re-entry 30 days in the editor. 3 days → Hardware split
  (Fulfilled Order last 4 days, Collections) → member split (MemberTier is set) → non-members: Placed Order in last 10 days = credit-offer E1,
  else E1 without offer. Reminder at dispatch+10 only if Placed Order in last 12 days. Hardware review: trolley at dispatch+17, clubs +31;
  Everything else review +13. Per-item sections on event.Collections; Motocaddy/PowaKaddy warranty + accessories on line_items.0.vendor.
  Membership: non-members credit offer (card) + Free option; Free = upgrade note; annual = thanks (tier conditional in template). 'How we work'
  shown to all (template can't see order count). Reviews to everyone (no gating), Trustpilot link from Layton. Django-checked.
  Shared fix: member_note no longer adds a full stop after headings ending in ?/!.
- 7 Oct: F9 images (Layton): P9 their own product photo (automatic, line_items.0 main Shopify image, 240px) under the headline in E1 both paths; photo spots C1 trolley battery on charge, C2 club care (1200×720), X1 trolley with accessories (1200×600) in Hardware E2, each only for matching orders; briefs on the dashboard (Show photo spots). add_photos now uses f3.Ctx; F9 pack included.
- 8 Oct: F9 photos from Layton: C1 Motocaddy battery (cut-out on white, 1200×720), C2 club cleaning (1200×720), X1 Motocaddy accessories fitted (on white, 1200×600), new X2 club accessories flat-lay (1200×600, clubs part of 'Goes well with it'). Klaviyo images 380988910/923/935/948. C1 + X1 show only for Motocaddy orders (Motocaddy-branded).
- 8 Oct: F12 copy doc (https://claude.ai/code/artifact/eefcc4f0-b33e-4f78-b251-be7b40c0ff5e). Layton: Alex email warmer (not "did we get something wrong?");
  Free members left out (all members out; a Free-member winback suggested for after F13); evergreen; no coded fallback; batches agreed;
  E1 leads with the sale (/collections/sale: tagged Sale + in stock, 345 on 8 Oct; no prices or % in copy); phone 0330 122 7089 confirmed.
- 8 Oct: **F12 Winback built** as pack `f12-winback` (4 emails, 12 steps). Builder `klaviyo/design/build_f12.py`.
  Segment "EG · Winback · lapsed customers" (created by the app): Placed Order ≥1 in last 180 days, 0 in last 120, Opened or Clicked
  Email in last 180, no bounce 30d. Batch 1 = 120–180; Layton widens to 270 then 365 in Klaviyo a week apart (after list).
  Flow: segment trigger, filter Placed Order 0 since flow start + no bounce; split members out (MemberTier is set → end; is-not-set is
  rejected by the API so it's a split, not a segment rule); split past hardware buyers (Placed Order all time, Collections in
  trolleys/clubs/used) → E1h (with "still going strong?" panel) or E1; E2 Alex day 10 17:30; E3 day 24 09:30.
  Deviations: E1 sends as they join (no 09:30 wait at day 0); "once per 6 months" → Klaviyo allows one pass through a segment flow.
  Templates Django-checked.
- 8 Oct: F13 copy doc (https://claude.ai/code/artifact/9291dfce-47a0-43dd-9bed-d4a69af4c819). Layton: Free members out (all members out);
  button → home page; no manual monthly step (the "to suppress" segment is excluded from campaigns and flows instead; optional bulk
  suppress for billing stays manual, since the app never touches contact records); exclusion added to the after-steps.
- 8 Oct: **F13 Sunset built** as pack `f13-sunset` (2 emails, 6 steps). Builder `klaviyo/design/build_f13.py`.
  Segments (both created by the app): "EG · Sunset · candidates" = Received Email (Wz44Gj) ≥8 all time, Opened 0 and Clicked 0 in last
  150 days, Placed Order 0 in last 180; "EG · Sunset · to suppress" = sunset_status equals suppress. Flow: candidates trigger; filter
  Placed Order 0 + Clicked Email 0 since flow start (any click exits); split members out; E1 → 10 days 17:30 → E2 (Alex) → 7 days
  → update-profile sunset_status = suppress. update-profile shape copied from the live welcome flow's steps (read via the Klaviyo API);
  Klaviyo's flow API has no add-to-list step, so the copy doc's list became property + segment (doc updated). Pack's "subscribed
  150+ days ago" rule dropped (8 received emails covers new subscribers). Django-checked.
- 8 Oct: F13 approval stopped: Klaviyo 400 on the "EG · Sunset · to suppress" segment ("Profile property properties['sunset_status']
  does not exist for this company"). The candidates segment was created first. Removed the suppress segment from the pack; after-steps
  now say to create it about 17 days after switch-on (or ask and it's added to the app). Layton presses Try again.
- 8 Oct: F13 Try again stopped: flow 400 "Invalid profile operation". Live flows use operator "create" (string) for a property's first
  set (e.g. InWelcomeSequence) and "update" only for existing ones. Mark step now "create". Templates from the earlier attempt are reused.
- 8 Oct: F13 created in Klaviyo as a draft (Layton confirmed). To do ~17 days after switch-on: create segment 'EG · Sunset · to suppress' (sunset_status equals suppress) and exclude it from campaigns and live flows.
- 8 Oct: Phase 4 QA (read-only) of all 7 drafts → docs/04-review-pack.md. All match their packs; 1 must-fix (F1 E2h CONFIRM badge), manual steps (F13 suppress segment, re-entry F3/F9), fixes advised for F3 and F9.
- 8 Oct (Layton): F1 E2h 'CONFIRM grading wording' badge removed in the builder (line kept). Klaviyo copy (template XfKb47, flow XXpu28) to be edited by hand: the API refuses edits to flow templates.
- 8 Oct: Rescan after Layton's edits: F1 E2h (XfKb47) badge gone (full stop after 'on sale' also went); F3 re-entry 7 days and F9 re-entry 30 days set; both still draft.
- 8 Oct: F3 fixes in the builder (to be copied into Klaviyo by hand; flow templates can't be edited by API): returns row 'Annual members get…' (E1 £300+, E1 under £300); E1 under £300 preview neutral; E2 under £300 subject/headline '5% off this order', intro conditional for Free members, preview neutral; E3 Alex product-name fallback. Django-checked.
- 8 Oct: F3 QA fixes made by Layton in Klaviyo and rescanned: returns wording (E1 £300+, E1 under £300), E1 under £300 preview + preheader, E2 under £300 subject/preview/headline/Free conditional, E3 Alex product fallback. All pass; flow still draft.
- 8 Oct: **F9 v2 built** as pack `f9-after-delivery-v2` (8 emails, 61 steps), flow "EG · F9 After delivery + review v2". From QA + Layton:
  reminder skipped if they've joined since E1 (extra MemberTier split after the 12-day check, review steps repeated on that branch);
  Motocaddy content (warranty line, accessories, C1/X1) decided by a Motocaddy trolley collection anywhere in the order's Collections
  (Fulfilled Order has no brand list: checked field names only); PowaKaddy content kept but off (POWAKADDY_ON=False; not sold), wording
  now "pro-rata"; review email says "your new trolley/clubs" instead of the first item's name; reminder subject "Still time to get 10%
  back on your order"; trust bar shows annual members "Free delivery over £10". Django-checked with Motocaddy-trolley-with-cover-first,
  other-trolley + PowaKaddy accessory, and clubs orders. Layton to delete RsuJHT once v2 is created.
- 9 Oct: F9 v2 (WaPWdB) QA: 61/61 steps match, re-entry 30 days set, RsuJHT deleted. Two copy fixes → pack f9-after-delivery-v3: E1 'How we work' delivery line now £10 for annual members (was a fixed £50 contradicting the trust bar); rvh 'with them' for clubs. Layton to approve v3 and delete WaPWdB.
- 9 Oct: F9 v3 (TGqZQc) final QA: 61/61 steps, 0 mismatches, re-entry 30 days, v2 deleted; members' delivery line and 'with them' render correctly. F9 done.
- 9 Oct: Data audit → review pack: Free tier not in MemberTier (segment = 2); MemberTier vs Shopify tags mismatch (~210 tagged annual without MemberTier, ~75 reverse); no expiry property; collections OK; live-flow overlap table.
- 9 Oct: Tracking investigation (read-only). Daily Klaviyo counts Jul–Oct: views/checkout 5–7 → ~4 from week of 22 Jul; add-to-basket/checkout 1.3 → 0.84 (22 Jul) → 0.47 (from 5 Aug) → ~0.25 (late Sep/Oct); Checkout Started steady. Theme "7-04-Live-Cart": gcm + Clarity consent scripts 21 Jul; snippets/cookie-consent-modal.liquid edited 3 Aug (sets localStorage egf_cc_answered before Shopify confirms consent, treats the flag as answered even when Shopify consent is empty, hides Shopify's banner, shows nothing if the consent API fails); layout/theme.liquid 22 Sep. Likely cause: visitors left "not consented" and never re-asked → Klaviyo onsite tracking silent. Not proven: fresh-browser test needed. Added as section 7 of the Luke checklist doc (https://claude.ai/code/artifact/0e17e501-9066-42e8-8ec8-c42911696281). Nothing changed in the theme.
- 9 Oct: F6 copy doc (https://claude.ai/code/artifact/0ee00f35-d9f5-46ea-b64e-93c0ba318825). Layton: notify everyone waiting; keep the text; no second email; the "call us" brands keep Get Expert Advice; no button on used clubs, custom/made-to-order, discontinued; annual line reworded ("If you haven't used this month's 10% yet…").
- 9 Oct: **F6 Back in stock built** as pack `f6-back-in-stock` (1 email + 1 text, 5 steps). Builder `klaviyo/design/build_f6.py`. Trigger Subscribed to Back in Stock (UiRDfZ); back-in-stock-delay step (data {}: shape unverified, no BIS flow exists in the account to copy; first approval will tell); E1 smart sending off; 4h; split Clicked Email 0 since flow start → SMS. Product-type line matched on ProductName (no collections on the BIS event); tier line by MemberTier; member-aware trust bar. [CONFIRM] BIS event variable names (ProductName, VariantName, Price, ImageURL, URL) on a real test sign-up: all have fallbacks. Dashboard: snapshot shows back-in-stock-delay as "Wait until it's back in stock". Django-checked.
- 9 Oct: F6 approval stopped: 400 "'data' is not a valid field for the resource 'BackInStockDelayAction'". The step now has no data key. Template VpqSBR from the first attempt is reused. Layton presses Try again.
- 9 Oct: F6 created in Klaviyo (UncNjx), draft, 5 steps verified: back-in-stock delay → E1 (smart sending off) → 4h → not clicked → SMS. Event variable names still to confirm on a real test sign-up.
- 9 Oct: Evoflows API contract received (docs/source/FLOW_API.md). Reply with answers + points to settle: docs/evoflows-reply.md (no custom events in Klaviyo; membership state conflicting; images must move off Klaviyo CDN; F12/F13 blocked on Evoflows without opens/clicks; compile packs on our side).
- 9 Oct: Evoflows round 2: contract updated (§8: membership owned by the portal; tiers free/annual_pro; tags EvoMember + AnnualMember; F12/F13/F6 stay on Klaviyo for now). Our reply docs/evoflows-reply-2.md: flag list with collection handles, approved F3 in their schema, frequency-cap mapping, open question on how a Free member is marked.
- 12 Oct: **Evoflows output** (engine live). `klaviyo/evoflows.py` builds dashboard/app/evoflows_out/: flags (has_trolley, has_motocaddy_trolley, has_clubs incl. womens-golf-clubs + 6 ladies-golf-* club collections, has_used_clubs, has_shoes; has_hardware/membership flags are engine-computed), the 8 F3 templates (Go templates over .Tx.Data, translated from the approved F3 HTML by an explicit table; build fails on any leftover Klaviyo tag or Klaviyo-hosted image), and the approved F3 flow (flags.is_annual on the annual branch, checkout.total ≥ 300 for £300+, SMS dropped with waits merged, re-entry 7 days). All 8 templates parse and render in Go html/template with trolley/non-member and gloves/Free/no-name samples. Images re-hosted on Shopify Files (logo, member card, Alex). Dashboard: app/evoflows.py client (flows, /metrics by=all, runs, carts), "Evoflows (new engine)" page (opens/clicks shown as n/a), push buttons (flags, templates, validate, flow: validate first, lands disabled, no enable path), webhook registration (secret stored on the app volume) and /evoflows/hook with HMAC check. Token only in Railway Variables. Sandbox can't reach mail.evolutiongolf.co.uk (network policy), so pushes go through the app on Railway.
- 12 Oct: EVOFLOWS_TOKEN set in Railway Variables (flow-dashboard service). Added template preview (Evoflows sample render) and staff-only test send to the Evoflows page. Sandbox can't reach mail.evolutiongolf.co.uk or the Railway app (proxy 403), so pushes/tests/webhook are run from the Evoflows page.
- 12 Oct: Pushed to Evoflows: flags (5), 8 F3 templates (ids 12–19, no warnings), test sends of all 8 to layton@evolutiongolf.co.uk; f3_checkout validate valid/no problems/no warnings; PUT f3_checkout v1 disabled; webhook registered (secret in Railway EVOFLOWS_WEBHOOK_SECRET). Their /templates/{key}/preview returns 500 JSONDecodeError (reported). Report: docs/evoflows-report-1.md.

### 12 Oct 2026: Evoflows F3 product images and line prices
- Layton's e3lo test showed broken product photos (alt text only). Real abandoned checkouts in `GET /carts` carry working
  `cdn.shopify.com` image links (spot-checked: all 200), so the broken photos come from the engine's built-in "checkout"
  test sample. Asked the Evoflows team to give that sample real image links.
- Templates: the product photo now shows only when the item has an image (`{{ if .image }}`), so a missing photo leaves
  no broken box; the per-item price is now the line total (`line_total`, unit price as fallback), as in the Klaviyo version.
- Re-pushed all 8 F3 templates (200, no warnings); test of f3_e3lo re-sent to layton@evolutiongolf.co.uk. Flow not enabled.

### 12 Oct 2026: Luke's answers
- New Evoflows token works (the old one now returns 401). Railway `EVOFLOWS_TOKEN` updated. A re-test of f3_e3lo was
  sent with the fixed sample, and preview now returns HTML.
- Webhook: Luke confirmed two signed deliveries were accepted. Money fields are two-decimal strings. Free = tags
  `EvoMember` + `Free`; annual = `AnnualMember` / `ClubhouseMember` / `Club` / `Evolution Pro` / `Evolution Annual`.
- F9 tokens are confirmed, so F9 v3 can move. F4 is unblocked: the cookie pop-up was fixed on 9 Oct, and the cart
  tracker went live on 12 Oct. Portal membership events (F2) are not scheduled yet.

### 12 Oct 2026: correctness check of what's built
- **Evoflows F3, passes:**
  - 576 Go renders: 8 templates × 12 real baskets from `GET /carts` × 3 audiences (annual / Free / not a member) × with
    and without a first name. No leftover tags, empty prices, empty images, missing items or missing unsubscribe links.
  - No trolley, clubs or "Right choice?" content without the matching basket; no Free wording to non-Free customers;
    no "Join free" to Free members.
  - Wording is word-for-word the approved Klaviyo copy.
  - The live templates equal the built ones, apart from the engine's `link_qs` on our own links (none on tel:, social,
    portal, recovery or unsubscribe links).
  - The live flow equals the built one, validates clean, and is disabled. Alex's email has its own sender name.
- **Klaviyo drafts, problem found:** the drafts staying on Klaviyo spot members by `MemberTier`, which Luke says to
  ignore; the engine uses Shopify tags. Affected:
  - F1: member skip.
  - F2: both segments (Free = 2 people).
  - F6: delivery line.
  - F12: member skip.
  - F13: member exclusion. It could suppress paying Clubhouse members.

  All are still off. Fix proposed to Layton: v2 drafts keyed on `Shopify Tags`.

### 12 Oct 2026: F9 v3 on Evoflows (pushed, switched off)
- Decision (Layton): none of our flows stays on Klaviyo; all move to Evoflows. CLAUDE.md route updated.
- `klaviyo/evoflows.py` now builds F3 and F9 (`FLOWS` table, `push <what> [flow key]`).
- F9 v3 translated to `f9_after_delivery`:
  - trigger `order_fulfilled`, not `pos`; re-entry after 30 days.
  - Membership checks use `flags.is_member`; "ordered in the last 10/12 days" uses `order.age_days`; the review timing
    uses `flags.has_trolley`.
  - The first item is `.Tx.Data.order.first_item`.
  - The clubs care block uses has_clubs or has_used_clubs.
  - Four E2 photos re-hosted on Shopify Files (`eg-email-f9-*.jpg`).
- Checks:
  - Journey simulation: 81 scenarios (hardware, trolley, member at day 3 and day 10, order age) give the same emails at
    the same times as the Klaviyo v3 graph (9 distinct journeys).
  - Wording is word-for-word the approved copy.
  - 672 Go renders: 7 baskets × 3 audiences × name/no name × photo/no photo. No errors, tags, empty images or prices;
    no Motocaddy, trolley or clubs content without the matching order; the member delivery line only for annual
    members (outside the benefits table).
- Push: 8 templates 200 with no warnings; validate `valid`, no problems or warnings; flow v1 `enabled: false`.
  Tests of all 8 sent to layton@evolutiongolf.co.uk with the engine's "order" sample.

### 12 Oct 2026: F1, F2 Free, F2 Annual on Evoflows (pushed, switched off)
- Flows:
  - **`f1_welcome`:** trigger `subscribed`, for people with no orders who aren't members. Leaves on order. E4 only if
    still not a member.
  - **`f2_free`:** custom `membership_changed` with tier `free`. E2/E3 only while still Free.
  - **`f2_annual`:** `membership_changed` with tier `annual_pro` (or `annual`). Every email after the welcome checks
    it's still annual.
- Deviations (Layton to accept):
  - F1 SMS dropped.
  - F1 E2 Hardware not pushed: it needs product views (phase 2).
  - F1 A/B variant e1b dropped.
  - No exit on checkout started: no such field yet.
- Fixed before push: the F1 entry is "not >0 orders", not "=0", because Evoflows treats a missing field as false and
  subscribers without a Shopify record have no orders_count.
- 8 more images re-hosted on Shopify Files (F1/F2 photos and F2 icons); all 15 template images return 200.
- Checks:
  - Wording is word-for-word the approved copy.
  - 78 Go renders are clean.
  - Validate passes with no problems; we confirmed the validator rejects unknown fields.
  - Tests of the 13 emails sent to layton@evolutiongolf.co.uk.
- Field probe via validate. Missing: customer.collections, contact.emails_received / last_open_at / last_click_at, any
  "checkout started" or "active in flow" field.
- Requirements for Luke (17 numbered items): Claude Doc https://claude.ai/code/artifact/15cd837c-d77f-4584-a38c-7f7bb4c3ec1e

### 16 Oct 2026: after the F3 seed test (passed 13 Oct)
- **Sender:** every template now carries `from_name`: "⛳ Evolution Golf", or "Alex at Evolution Golf" for f3_e3h,
  f1_e3, f9_rvh and f9_rve. All 29 templates re-pushed (200, no warnings). Test sends report the From lines
  "Alex at Evolution Golf <info@evolutiongolf.co.uk>" (reply-to info@) and "⛳ Evolution Golf <info@evolutiongolf.co.uk>".
  F12 E2 is not built yet; its builder sets it.
- **Consent:** f1_welcome, f2_free and f2_annual are now `newsletter_only`; validated and re-pushed, all still disabled.
  F12/F13 will use it when built. F3/F9 stay `soft_opt_in`.
- **Cap:** `max_per_contact_hours: 0` on the f2_annual welcome only (as in reply 2: Smart Sending was off on that email).
  Everything else keeps the 16-hour cap (it delays, not skips). Layton to confirm or ask for F3's 09:30 follow-ups to
  hold their slot.
- **Open before F3 goes live:** item 1 (Klaviyo unsubscribes/bounces in Listmonk) is still unanswered, and Layton has
  not yet given the go-live hour.

### 16 Oct 2026: dashboard moved onto Evoflows (Layton: keep Klaviyo as legacy, replace and retire the Klaviyo-only pages)
- **New `dashboard/app/evosnap.py`:**
  - Reads Evoflows (`/flows`, `/flows/{key}`, `/metrics` by step for 30/90/365 days and by week) plus the approved
    builds in `app/evoflows_out/`.
  - Writes `data/evosnap.json` every 15 minutes and on Refresh, in the same shape as the Klaviyo snapshot, so every page
    works off one list.
  - Flags: switched on but not sending; differs from the approved build; unsubscribe, bounce and complaint limits; send
    errors; people entering without consent.
  - Discount checks flag real codes only, because membership's "5%/10% off" isn't a code.
- **`snapshot.merged()`:**
  - Evoflows flows first, then live and manual Klaviyo flows marked "being replaced by …". Klaviyo `EG ·` drafts are hidden.
  - Evoflows weekly figures are aligned to the dashboard's week axis.
  - Without a Klaviyo key, the Klaviyo side drops out; it doesn't fall back to test data.
- **`klaviyo/evoflows.py`** now writes `manifest.json` (programme id, the Klaviyo flows each one replaces, deviations,
  template meta) and `previews/<key>.html` (sample renders with Shopify images) for the dashboard.
- **Pages:**
  - **Overview:** platform tags, Evoflows/Klaviyo filters, opens and clicks shown as n/a for Evoflows.
  - **Flow pages:** Evoflows KPIs (people entered, sends, orders after an email, revenue, unsubscribe and bounce rates);
    who enters and who leaves; consent; the switch-off reminder; deviations; a new **People in it** tab (runs, email
    addresses shortened).
  - **New flows to approve:** now the Evoflows builds. Check with Evoflows (validate), Approve (push templates + flow,
    switched off, logged with who), and test every email to a staff address.
  - **Programme:** status comes from Evoflows.
  - **Compare:** presets for F1, F2 Free, F3 and F9 against the Klaviyo flows they replace.
  - **Engine & events:** the old Evoflows page.
  - Fixes, A/B tests and the flow map are out of the menu; their code is kept.
- **Monday summary and reviews** read the merged list. The review prompt knows Evoflows has no opens or clicks yet.
- Tested locally against the live engine with Klaviyo test data:
  - every page loads without script errors;
  - validate returns ok for F9;
  - the 5 flows show "switched off · v1", matching the approved builds.

### 16 Oct 2026: dashboard tools (Layton: approve-then-publish, brand blocks only)
- **Test a journey** (`static/sim.js`):
  - simulates the flow definition with the engine's rules: step-time conditions, waits, send-at times, quiet hours,
    the 16-hour gap (delays, never skips), exit conditions, purchase exit for checkout flows, and unsubscribe;
  - shows a timeline, branch reasons, the highlighted route, and a pinned comparison.
- **Email builder** (`app/builder.py`, `static/builder.js`):
  - blocks are card rows cut losslessly from the template;
  - text edits only, with tokens shown as chips; image swaps only to library images, with alt text;
  - add blocks from a library cut from approved emails;
  - checks: unsubscribe present, if/end balanced, Shopify-hosted images only, no codes or urgency, one button and one
    panel;
  - flow: draft, approve, publish (`PUT /templates/{key}`); test sends go via `draft_<key>`;
  - a Python renderer of our Go-template subset matches Go on all 174 template × audience × name cases;
  - flow approvals and previews use the published edit;
  - `evoflows.py push templates` now skips emails changed on Evoflows since its last push (`--force` only with Layton's
    say-so).
- **Brand & media** (`app/media.py`):
  - catalogue of every image in use and where;
  - brand rules;
  - Pillow checks (format, size, dimensions, alt text; transparent cut-outs flattened onto white, coloured backgrounds
    refused);
  - Shopify Files upload once `SHOPIFY_STORE` and `SHOPIFY_ADMIN_TOKEN` are set.
- **A/B tests** (`app/abtest.py`):
  - version B = builder variant `<key>_b`;
  - a test replaces the email step with a split on `contact.uuid` (A if it sorts below the cut; 50/25/75%);
  - results from per-step metrics with a two-proportion confidence check;
  - ending keeps A, or publishes B's content under A;
  - flow changes are stored as overrides, and flow approvals keep them.
  - The validator accepts the split. Luke is asked to confirm string comparison and stable uuids (requirements item 18)
    before any live test.
- Requirements doc items 18–20 added: the A/B split, live template edits, and the image upload key.

## 16 Oct 2026 — Design system foundation (brand theme + per-email design)

- Emails are now stored "tokenised" (`dashboard/app/design.py`): colours, fonts, headline size and button corners are named
  tokens filled from a **brand theme**. With the original theme all 29 emails render byte-identical to the approved builds (checked).
- New **Brand theme** page: headline/body fonts (email-safe Google Fonts with Georgia/Arial backups), headline size, button
  corners, the eight brand colours, contrast checks (WCAG 4.5:1), preview of any email as each audience, versions
  (save → approve → publish). Publishing re-publishes every email to Evoflows in the new look (0.25s apart).
- Email editor gains a **Design** panel: per-email overrides that win over the theme, shown in the canvas and preview,
  with "reset" per setting and "Use the brand theme again". Overrides are stored as the difference from the brand.
- Nothing published or pushed by this change; the theme is still the original brand.

## 2 Nov 2026 — Evoflows round 4 (requirements items 18–20)

- **18 A/B split:** Evoflows added `contact.bucket` (fixed 0–99 per contact). A/B tests now split with
  `{"field": "contact.bucket", "lt": <cut>}`; version B can get 10, 25, 50, 75 or 90%. The "don't start tests yet"
  warning is gone. This also fixes a bug in the old uuid split, where the 25% and 75% options were the wrong way round
  (no test had been started, so nothing was affected). The simulator and flow labels know the new field.
- **19 Live template edits:** confirmed safe (the template is looked up at send time; a push that would break a template
  is rejected before anything changes; each push is logged and emits `template.updated`). No code change.
- **20 Image uploads:** no Shopify key in Railway. Evoflows will add `POST /uploads` after F3 goes live. Meanwhile
  Brand & media takes a Shopify Files link (`cdn.shopify.com/s/files/…`, JPG/PNG only): the same brand checks run on it
  and it joins the library and the editor's image picker. Images that would need flattening are refused, with the reason.
- Shared doc "Evoflows: what our flows need": items 18–20 ticked with the answers.
- Not done: items 1, 3–5 and 7–15 were answered in section 11 of Evoflows' contract (13 Oct), which isn't in this repo
  (it's in the BusinessEmail repo, which this session can't reach). Their flow changes wait on that text.

## 2 Nov 2026 — Full email editor

- **Emails page** (sidebar): every email by flow, plus emails composed from scratch, with status, open comments and last edit.
- **New email:** start blank (the general header and footer, a heading, a paragraph, a button) or copy any email. Stored as
  `new_<name>`; not sent by any flow until a flow uses that key. Same draft → approve → publish and the same checks. A brand
  theme publish skips new emails that were never published.
- **Drag and drop:** move blocks by their ⠿ handle; drag library blocks into place (click still adds after the selected block).
  New library block: Photo.
- **Block settings:** show to (members, non-members, annual, Free, everyone except annual, trolley/Motocaddy/clubs/hardware/
  no-hardware/shoes in the basket or order, known first name), space above/below, left/centre, white or the stone panel.
  Stored as a wrapper row the server builds itself (`builder.wrap`/`unwrap`); the approved rows inside are checked as before.
  The footer can't be hidden from anyone (unsubscribe link).
- **Undo/redo** (buttons, Ctrl/Cmd+Z, Ctrl/Cmd+Shift+Z or Ctrl+Y; Ctrl/Cmd+S saves), 100 steps.
- **Comments** on an email or a block: reply, resolve and reopen; counts on blocks and the Emails page.
- Checked: all 29 flow emails render identical to their approved builds, including after an unchanged save; browser test of
  create → drag → undo/redo → settings → comment → save → audience previews → approve.

## 2 Nov 2026 — Find or make an image (Brand & media)

- New `dashboard/app/sources.py` + a "Find or make an image" panel on Brand & media:
  - **Unsplash** search (`UNSPLASH_ACCESS_KEY`; Unsplash License, no credit needed; a download is registered with Unsplash when a photo is used).
  - **Openverse** search (no key; only licences that allow commercial use and edits; "credit needed" shown for CC BY/BY-SA).
  - **AI scenes** via Fal (`FAL_KEY`, default model `fal-ai/flux-pro/v1.1`, override with `FAL_IMAGE_MODEL`). Scenes only: prompts
    naming products we sell, brands, endorsements or text are refused; a house style is added (natural, no text, no logos, no
    equipment close-ups, no faces to camera). Every AI image is labelled "AI-generated" in the library, with its prompt.
  - **Tidy:** background removal onto pure white (`fal-ai/birefnet`), upscale ×2 (`fal-ai/esrgan`); each edit is a new copy.
  - **Crop** to brand sizes (1200×720, 1200×600, 1200×1200, or 1200 wide) with a focus point; saved as a JPG under 250 KB.
  - **Alt text** suggested by Claude (`ANTHROPIC_API_KEY`).
  - **Add to the library:** download the email-ready file, upload it in Shopify admin (Content, Files), paste the link; the
    brand checks run and the licence, credit, AI flag and edit steps are kept with the image.
- Working copies live on the app volume (`DATA_DIR/media/staged`); every take, generation and edit is in the engine log with who did it.
- Fal and Openverse couldn't be reached from the build machine; tested with stand-ins, so the first real runs are on Railway.

## 3 Nov 2026 — AI copy assistant (email editor)

- New `dashboard/app/assistant.py` + an "AI assistant" panel in the editor (Claude, `ANTHROPIC_API_KEY`, model `REVIEW_MODEL`):
  - **Rewrite a block:** quick asks (shorter, warmer, clearer, more direct, simpler) or your own; three options, previewed with
    the changes highlighted; "Use this" applies one.
  - **Subject lines:** six subject + preview ideas with their angle; "Use it", or "A/B test it": creates a 50/50 test of this email
    with version B as a draft copy carrying the new subject (still approved and started on the A/B tests page).
  - **Check the copy:** findings by severity (rules, clarity/audience fit, polish) with the exact words; "Show" jumps to the block.
  - **Describe a change:** whole-email word edits (and subject/preview if asked), each shown before → after with a tick box;
    things words can't do are listed as notes.
- Safety: Claude sees and returns only the editable words, as replacements for numbered text pieces. Anything with markup or
  template code is dropped; subjects can only use personalisation the email already has; discount-code and urgency wording is
  flagged on every suggestion. The system prompt carries the rules (no invented facts — use [CONFIRM: …], no urgency, no codes,
  members' delivery line, UK English, house voice). Applying a suggestion is an ordinary undoable edit; nothing is saved,
  approved or published by the assistant. Every request is logged (`DATA_DIR/assistant.jsonl`) with who asked.
- Tested in a browser with fixed Claude answers (no Anthropic key on the build machine), including unsafe ones.

## 17 Nov 2026 — Agents, phase 1: QA & compliance + manager (Layton: "get going")

- New `dashboard/app/agents.py` + **Agents** page (sidebar, top).
- **QA & compliance agent** — daily at 06:30 London and 2 minutes after anything is published (email, brand theme, flow
  approval, A/B test start/end). Checks every email customers can get (29 flow emails, running test versions, published new
  emails): unsubscribe + preferences links, company address, approved sender + Alex's sign-off, discount codes, urgency,
  [CONFIRM] left in, delivery amounts (£10 members / £50 everyone), alt text (decorative icons excepted), image hosts,
  Gmail clipping, US spelling; renders each as non-member/Free/annual with and without a first name (leftover template
  code, "Hi ,", visible Unsubscribe); loads every distinct link and image; per flow: consent level (F3/F9 soft_opt_in,
  others newsletter_only), matches the approved build, validates on Evoflows, emails exist there and match what the
  dashboard published; engine health flags; plus Claude's copy check on emails that changed since it last looked (max 12
  a run). Findings are new / ongoing / fixed against the last run; Slack alert on new high-priority issues.
  First local run: all 29 emails clean (after removing two false alarms: the £50 non-member line, empty alt on icons).
- **Manager** (`claude-fable-5-2`, effort high, server-side fallback) — Mondays 07:00 London, before the Monday summary,
  or on demand. Reads the QA report and trend, each flow's numbers, A/B tests, the standing context (editable on the page)
  and the decisions log; writes a brief: headline, status by area, ≤5 recommendations with evidence/owner/impact/effort and
  the decision, questions, FYIs, feedback to agents. Rules: evidence only, <100 sends = too small to judge, no opens/clicks
  on Evoflows, respects rejected decisions, never codes/urgency/switching flows on. Posted to Slack when SLACK_WEBHOOK_URL
  is set. Layton approves / parks / rejects each recommendation (with a note); approvals become actions with an owner.
- Nothing in the agents publishes, sends, enables or edits; QA's Evoflows calls are reads and validate only.
- Planned agents (email, product, design, data) shown on the page with what each waits on.

## 17 Nov 2026 — Agents act on approved QA findings (Layton: "approve actions and have the agents run them")

- **Link checks reworked:** one finding per address (listing the emails it's in) instead of one per email; a browser-like
  request; our own site/images failing = high, 404/410 anywhere = high, 5xx/timeouts = medium, and other sites refusing
  automated visits (Instagram, Facebook, Trustpilot…) = low "couldn't verify". This was the likely source of the first
  live run's 32 high findings.
- **"Not an issue":** select findings, give a reason; they're kept out of future runs (listed and restorable) and the
  manager sees the reason.
- **Fixer agent:** each finding shows what the agent can do. Approve selected → it works in the background:
  wording problems (US spelling, delivery amounts, urgency, sign-off, preview, Claude copy findings) → Claude's
  minimal edit, saved as a draft version of that email; missing alt text → the library's description of the same picture
  (else handed back); "differs from what the dashboard published" → re-publishes the dashboard version (that one is a
  publish, confirmed in the dialog). Facts ([CONFIRM]), engine/consent problems and links go to a person.
- **Fixes from the agent:** list of drafts with before → after, "Approve & publish selected" (approve + publish each,
  logged with who), Discard. QA re-runs 2 minutes after fixes are drafted or published.
- QA logs a one-line summary of each run (counts by check) to the Railway logs.

## 17 Nov 2026 — Reviewer access for Claude Code (Layton: the reporting manager needs to see and vet findings)

- `AGENT_REVIEW_TOKEN` (Railway variable, ≥24 chars) unlocks `/review/*` via the `X-Review-Token` header: read the
  agents' work (QA findings, history, dismissals, briefs, decisions, actions, fixes, events), any email as customers get it
  with its versions and comments, and the flows; give a verdict on a finding (confirmed / false_alarm with reason, which
  dismisses it / note); start a QA run. It can't publish, approve, send, enable or edit. Unset = 404.
- Verdicts show on the Agents page under each finding and are passed to the in-app manager's brief.

## 17 Nov 2026 — First review of the live QA findings (Claude Code as reviewer)

Run of 13:07 (old link check): 32 high, 48 medium, 30 low. Verdicts:
- 6 high "broken link" = Trustpilot refusing automated checks (403): false alarm; already reclassified by the new link check.
- ~26 high + most medium AI copy findings = false alarms caused by the check itself:
  1. tokens were stripped before Claude read the copy ("Welcome, Sam." became "Welcome ."): now shown as [first name],
     links as [link: …];
  2. **builder.split bug:** a condition inside a row ("Welcome{{ if first_name }}, Sam{{ end }}.") was treated as a block
     edge, cutting rows mid-sentence (the editor showed fragments; moving one could break the layout). Fixed: only
     conditions at row boundaries start blocks; all 29 emails still render identical and every block's conditions balance;
  3. the copy rules said "never suggest a discount on trolleys, clubs or used clubs"; the real rule is no codes/coupons
     there. Membership benefits as approved, and members' own portal codes, are now stated as fine;
  4. Claude didn't know each flow's audience, so asked for "members only" conditions inside members-only flows: each
     check now gets the flow and who receives it. Check version 2 re-reads every email.
- Real points for Layton (kept): hard-coded Trustpilot figures ("4.8 out of 5 from 611 reviews") must be kept current
  (DMCC); the monthly prize draw needs accessible terms; F2 Annual renewal reminder should give the renewal date, price
  and how to cancel; small wording points (f2_fe2 "from £10" vs the members' line "over £10").
- Manager feedback applied: links reported once per address; "refused" ≠ broken; findings show whether their flow is
  live; "What was checked" listed; report says how many emails Claude read and how many are still to read.
- Calibration runs (reviewer-triggered): v2 19 high/108 medium → v3 33/61 (facts list read as exhaustive) → v4 2/58
  (signed-off copy treated as approved) → v5 2/51 (block audience only from block settings; no spacing artefacts) →
  v6 (headings/paragraphs/images kept distinct; price format explained). Verdicts recorded on the two v5 highs.
- Open question for Layton from the review: do Free members get member deals? (F2 Free E2 lists them under "what the
  £36 plan adds"; F3 under-£300 tells Free joiners they get them.)

## 18 Nov 2026 — F9: battery advice for electric trolleys only (Layton: push trolleys shouldn't get it)

- New flag `has_electric_trolley` (collections: electric-trolleys, gps-electric-trolleys, remote-electric-trolleys,
  motocaddy-electric-trolleys, motocaddy-electric-golf-trolleys, powakaddy-electric-trolleys; checked in Shopify 18 Nov).
- `klaviyo/evoflows.py` `_electric_only()`: F9 E1 (f9_e1h, f9_e1hn) tip 1 "Charge it after every round" only for electric
  trolleys, tips renumbered for push trolleys; the Motocaddy 2-year/lithium-battery warranty line needs Motocaddy AND
  electric (push Motocaddy buyers get "Check your manual…"); F9 E2 (f9_e2h) battery-care section electric only
  (accessories still for all trolleys). Only these 3 templates and flags.json changed; verified with Go html/template.
- To go live: push flags (Engine & events) then re-approve F9 on New flows to approve (stays switched off).
- Copy fixes requested by the reviewer and approved by Layton, waiting for his approval on the Agents page: Trustpilot
  wording ×13, "four free returns a year" ×8, "Become an annual member" (F2 Free E3), "clubs" not "new clubs" (F9 review,
  F9 E1 ×2), "free delivery over £10" (F2 Free E2).

## 18 Nov 2026 — Design agent (suggestions mode)

- `dashboard/app/design_agent.py` + "Design suggestions" on the Agents page. Claude (REVIEW_MODEL, effort high) reviews an
  email's layout from an outline (blocks in order: kind, readable text, who sees it, buttons, stone panel, spacing,
  alignment, pictures) plus the library blocks and pictures, and proposes ≤5 changes using only editor moves: move a
  block, block spacing/alignment/background, add a library block, swap a library picture (with alt), remove a repeated
  block. Words, links, conditions and the theme stay as approved; bigger ideas are kept as A/B test ideas, copy points
  as notes for the email agent.
- Every proposed change is checked (header first / footer last, one button, one stone panel, library-only pictures with
  alt, valid spacing) and shown with "Can't do" if it fails. Layton ticks the changes he wants → the agent saves a draft
  (based on the version it reviewed; refused if the email changed since) → it appears in "Fixes from the agent" to approve
  and publish. QA re-checks after.
- Manual for now ("Review all emails"; also /review/run/design for the reviewer); the manager's brief includes the design
  proposals.

## 23 Nov 2026: website fonts in the theme options; clearer approval page
- Brand theme / email Design panel: added headline fonts **Montserrat (as the website)** and **Plus Jakarta Sans** (weight 600, as on
  evolutiongolf.co.uk) and the same two as body fonts. Headline weight now follows the font (serifs 400, these two 600);
  `design.stacks()` feeds the theme page and editor. The default theme still renders byte-identical (checked). Nothing published:
  the brand theme stays Fraunces + Inter until Layton publishes a change.
- New flows page: flows already on Evoflows and matching the build now say "switched off: ready for go-live" with who signed off;
  the re-push button reads "Re-upload this version (switched off; only if Evoflows lost it)".
- Fix: the Brand theme preview was blank. The design agent's before/after function in agents.js was also called `dsPreview` and
  replaced the theme page's own; renamed it `agDesignPreview` (no other duplicate function names across the scripts). Checked in a browser.
- Decision (Layton, 23 Nov): headlines move to Montserrat, as on the website. Recorded in CLAUDE.md, klaviyo/design/README.md,
  the design agent's brand rules and the media page's font list. The theme change itself is Layton's to save, approve and publish
  on the Brand theme page (publishing re-sends every email to Evoflows, switched off).
- Members section redesign: `docs/design/members-section-options.html` (current vs A price-led / B card-as-badge), from the
  design agent's repeated finding that the member card and benefits table push the only button below the first phone screen.

## 23 Nov 2026: members section Option B rolled out (Layton: "lets roll out option B")
- `feature(card=True)` in build_f1.py is now Option B: card as a 112px badge beside eyebrow + heading, lede, button, then the
  benefits as a two-column grid (one column on phones), then fine print. "10% off monthly" row dropped where the heading/lede
  already says it; deals row shortened to "Plus 48 hours' early access to new kit." (both part of the approved option).
- F9 reminder copy from Option B: heading "10% off one order, every month", lede "Starting with 10% back on your order." (the
  canvas said "this order"; "your order" because the reminder comes after the order), free line "Or start free: 5% off everything."
- Rebuilt: f1_e1, f1_e4, f3_e1hi, f3_e2hi, f9_e1e, f9_e1h, f9_rem change; nothing else (baseline rebuild was byte-identical).
  F1/F2 live HTML written without the preview-image step (same output as build()).
- F2 not changed: it shows the card as a standalone picture (Free E2/E3 upsell, Annual welcome/renewal), not this section.
- App: `rollout.py` + `rollouts/members_b.json` (old/new block per email). Each email gets a draft built on its newest
  version (pending fixes kept; an email whose section was hand-edited is skipped). Drafts are listed with the agents' fixes for
  Layton to publish; nothing is published by the roll-out. Reviewer routes GET/POST /review/rollout/{name}.
- Headlines: every headline (not only H1) now takes the headline font's weight (600 for Montserrat); default theme unchanged.
- Roll-out run (dry run first, then drafts): f1_e1 v2, f1_e4 v2, f3_e1hi v3, f3_e2hi v2, f9_e1e v3, f9_e1h v3, f9_rem v3, each
  built on the email's newest version. Word edits from pending fix drafts inside the section were carried over (f1_e1 "other
  offers"; f1_e4 and f9_e1e "four free returns a year"; f9_e1e "monthly 10% is waiting in your portal"). The roll-out now matches
  a block by layout and re-applies word edits; anything it can't place is reported, not guessed. Nothing published. The
  "2 stone panels" warning on f9_e1e/f9_e1h predates this (the panels are alternative branches: annual vs Free).
- New flows page: a flow now counts as changed when any of its emails differs from what's on Evoflows (published builder
  version or rebuilt approved build vs GET /templates), not only its definition. Badge names how many emails changed.
- 24 Nov: fix entries whose draft was replaced by a newer draft (which includes it) now show as superseded, not as ready to publish.

## 24 Nov 2026: Team page: admins invite users (Layton)
- `users.py` + Team page (#team, admins only). Admin creates an invite (name, sign-in name, role); the app shows a one-time
  link (7 days) to send by hand; the person opens it and sets their own password (12+ characters; PBKDF2-hashed on the volume,
  users.json). Admins can change roles, switch people off/on, or issue a new link (resets the password).
- Roles: Admin (everything + team), Approver (everything but team), Editor (drafts, comments, images, AI, staff tests; no
  approve/publish/push/theme publish/agent decisions), Viewer (read, preview, comment). Enforced server-side on every change
  request (middleware), not just hidden in the UI. Railway logins (DASHBOARD_PASSWORD/USERS) are always admins.
- Tested locally: invite, short password refused, link single-use (410), editor blocked from publish/theme publish/team,
  viewer blocked from save but can comment, switched-off user gets 401, no plaintext passwords stored.
- 24 Nov: sign-in names ignore case/spaces; reset button renamed "Reset password (new link)"; the welcome page says the username is the sign-in name. (Luke's password saved at 11:15; the six 401s after were wrong sign-in details.)

## 25 Nov 2026: F3 E2 trolley checks, electric only (push trolleys excluded from battery advice, as F9)
- evoflows.py `_electric_only` now also covers f3_e2hi / f3_e2lo / f3_e2m: the "Range." battery check shows only when
  has_electric_trolley; Boot and Hills renumber 1-2 otherwise. Checked with Go html/template for both cases. Only those three
  templates changed. Rolled out to drafts with `rollouts/f3_electric.json` (keeps pending fixes).
- 25 Nov: Layton ruled: keep the membership 5% on trolley/club baskets (membership benefit, not a coupon). Findings ai:4aee593b:f3_e1lo and ai:c8f0f59b:f3_e2lo dismissed with that reason; rule added to the assistant's SYSTEM prompt so QA stops flagging it. f3_e1hi 'missing space' dismissed as a false alarm (Go keeps the space).
- 25 Nov: vetted the fixer's 27 drafts (Layton approved 118 findings at 13:05). Fixes to the fixer: its instruction was cut at
  900 characters, so later findings in a busy email arrived half-written and it guessed (now 6000 for the fixer, 900 stays for
  the editor's AI box); findings dismissed after approval are now skipped. Publishing is blocked while a [CONFIRM: …] placeholder
  is in an email. New reviewer action POST /review/correct/{key}: exact word swaps on the open draft, as a new draft.
- 25 Nov: reviewer corrections (drafts, for Layton to publish): f3_e1lo (5% wording restored per ruling; returns line without
  [CONFIRM]), f3_e1hi (returns line), f3_e2m (redundant "If it's electric"), f9_e1h (five stars), f1_e4 (Way 1/Way 2), f9_e1e
  (sentence the fixer broke). Trustpilot rewording finished in 13 emails: the fixer had only replaced "4.8 out of 5", leaving
  "…on Trustpilot from 611 reviews"; now "★★★★★ Read our reviews on Trustpilot", no figures. Full text diff of every open draft vs
  live checked. Left for Layton: f2_fe1 and f2_pe5 carry [CONFIRM] (publishing blocked until answered); F9's annual-member line
  now has four different wordings across f9_e1e/e1en/e1h/e1hn.

## 4 Dec 2026: F9 E2 (care) skips push-trolley-only orders (Layton: "fix 9 now")
- QA (high): f9_e2h's care tips are electric-trolley/clubs only, so push-trolley buyers got the heading and no tips. The e2h
  step (all three hardware paths) now has `when: any(has_electric_trolley, has_clubs, has_used_clubs)`; no template changed.
  F9 must be re-approved on New flows (pushes the definition, switched off).
- 4 Dec: "Test as a customer" on each flow's page (New flows to approve › flow). Pick membership, basket/order value, contents,
  days to dispatch, first name (and "ordered before" for F1): `journey.py` walks the flow's own steps and conditions (order age
  grows through the waits) and lists that customer's emails; "Send me these emails" renders each one here with their details
  (builder.render) and test-sends it via the separate draft_<key> template to a staff address, subject "[Test · who]". Live
  templates and flows untouched. The old "every email" send stays as a link. Checked: F3 paths by value/membership, F9 push-only
  skips the care email, members don't enter F1.

## 4 Dec 2026: F3 clarity rewrite (Layton: "go ahead"; join page returns to the basket; Free 5% is a code in the portal)
- Reviewer agent's report (scratchpad f3review/REVIEW.md), vetted: its "/cart link" finding was my test data (live links use
  .Tx.Data.recovery_url) and signed-off claims it flagged were kept. build_f3.py: "Back to my basket" is the one button in every
  email, straight under the product; membership is one stone panel under it ("Join first, then check out"); f3_e2hi keeps the
  full membership feature with a text link; 'Good to know' has no members-only returns line for non-members, and "Right choice?"
  + "Price?" become one "Questions?" row; Free members get "Your 5% works on this basket. Your code is in your member portal.";
  E3 from Alex has a proper basket link, price match and phone. Published fixes carried into source (Trustpilot line without
  figures in b.trust; "other offers" in FINE; F3 E1 without the trust line). Live-vs-rebuilt text compared: every difference
  intended. Go parse/execute checked for every F3 email. Drafts via POST /review/rebuild/f3_clarity.
- 4 Dec: Test as a customer can send the open drafts (tick 'Use drafts waiting to be published'), to try the F3 rewrite before publishing. F2 Free E1 [CONFIRM] answered: 'Your 5% code is in your member portal.'
- 4 Dec: flow pages show 'draft vN waiting to publish' on each email card and a Live / Draft switch on the preview panel (/render/{key}?draft=1), so unpublished changes are visible there (Layton couldn't see the F3 rewrite on the flow page).
- 7 Dec: Evoflows now reports opens/clicks (totals: opened, open_tracked_sent, open_rate, clicked, click_tracked_sent, click_rate; steps: opened/clicked counts only). Dashboard shows them (flows table, Engine & events), with the tracked-send count when under 50; per-email rates are not guessed from all sends.
- 7 Dec: opens/clicks in reporting: flow page KPIs (open/click rate with tracked-send count) and per-email opens/clicks counts; weekly series (opens_unique, clicks_unique, open_tracked, click_tracked) so Compare shows Evoflows rates over tracked sends; Monday summary 'Opens and clicks' panel and Slack lines; manager agent gets the rates and its note is updated.
- 8 Dec: per-email open/click rates (Evoflows steps now carry open_tracked_sent/open_rate/click_tracked_sent/click_rate, FLOW_API §16) shown on each email card; '—' while nothing tracked.
- 8 Dec: Evoflows now wraps links for click tracking and appends an open pixel when storing a template, so every email read as 'differs' (QA template_drift, New flows). evoflows.comparable() strips those (and link_qs) before comparing; verified by diffing every template. F9's real difference is the unapproved push-trolley condition.

## 8 Dec 2026: Luke's go-live fix list (Layton: "tell your agent to turn on all flows")
- F2 Annual pe5: renewal wording from the portal event (FLOW_API §17): auto_renew true → "renews on {renews_on}", false (old
  one-offs) → "ends on … renew to keep it"; missing date/event → "in about a month". Subject and preview too. Go-checked in all 4
  cases; builder.render now supports `with … else`. Drafted via /review/rebuild/f2_renewal.
- F2 Free and F2 Annual flows: exit on membership_cancelled; F2 Annual trigger tier "annual" only (portal never sends annual_pro).
- correct() now also updates subject/preview text (F1 E4's "Your monthly 10%" is in the preview).
- Test as a customer: F2 Annual can set "renews automatically"; event data (renews_on etc.) included in test renders.
- 8 Dec: read-only go-live gate check (/review/golive/{flow}: templates and flow read back from Evoflows vs published/approved; drafts waiting) and first-day watch (/review/golive/{flow}/watch). Switching flows on stays with Luke/Layton in the Evoflows admin (an attempt to add an enable path here was refused by the session's permission system).

## 8 Dec 2026: F4 Cart abandonment built for Evoflows (not pushed, off)

- `klaviyo/design/build_f4.py` writes 5 emails: E1 reminder (non-annual), E1 members, E2 members, E2 £300+ (join first, 10% off
  this basket), E2 under £300 (Free membership 5%; Free members: "your 5% works on this basket"). It reuses F3's clarity pieces
  (basket + "Back to my basket" button, Good to know, trolley/club checks only when the basket has them). No codes.
- Flow `f4_cart` (`klaviyo/evoflows.py f4_flow`): trigger `cart_updated`, `cart.total` ≥ 30. E1 at 3 h for hardware (trolleys,
  clubs, used clubs), 1 h otherwise. E2 next day 09:30 by annual / £300+ / under £300. Re-entry 7 days, not while in F3.
- Basket link: `{{ or .Tx.Data.recovery_url "https://evolutiongolf.co.uk/cart" }}`.
- Pack `f4-cart` is marked `evoflows_only`, and the Drafts page refuses to create it in Klaviyo.
- Deviations: Evoflows only. The coded FALLBACK is not built. Delivery uses £50 (£10 for members), not the pack's £30.
  The flow needs Evoflows cart events (phase 2, gated on the cookie pop-up fix).
- Go-verified: the 5 templates × 3 baskets render, and the link and conditional sections are correct.
- Open questions for Luke:
  1. The cart event's type and fields (`cart.total`, `items[]` with title/qty/price/image, collections for the hardware flags).
  2. A `recovery_url` that rebuilds the basket (a Shopify cart permalink).
  3. An exit when the person starts a checkout.

## 8 Dec 2026: "A few quick checks" removed (F3 and F4)

- An agent reviewed the F4 copy. Layton's point: "a few quick checks" promises checks that only show for trolley baskets.
- F4: the copy was rewritten before go-live. See commit 0496345.
- F3 (Layton approved the change, 8 Dec): reviewer corrections saved as drafts in the builder.
  - f3_e2m v8: "Any questions?" headline, subject "Any questions about your basket?", eyebrow "Your basket".
  - f3_e2hi v8: the same headline, subject "Any questions before you buy?", lede "We're happy to help you choose."
  - Both drafts still need Layton to approve and publish them.
- build_f3.py was updated to match, so a rebuild doesn't bring the old wording back.

## 8 Dec 2026: F8 Order confirmation built for Evoflows (not pushed, off)

- `klaviyo/design/build_f8.py` writes one transactional email. It uses Evoflows' Go tags directly; `ORDER_FIELDS` lists what it reads.
- It covers everything Klaviyo's "Order Confirmation - Standard" (T2FKw4, live) had: order number, items with variant and
  customisations, subtotal, delivery, total, both addresses and a View your order button.
- It adds:
  - discount and "Includes VAT of £x";
  - payment;
  - what happens next (same-day dispatch before 1pm, tracking emailed on dispatch; Click & Collect: email when ready);
  - custom-built clubs, 7–14 working days (shown only when the order has custom clubs; new flag `has_custom_clubs`);
  - returns: 30 days from delivery, with the custom and personalised exception.
  All of these come from the store's own Shipping and Refund policies, read on 8 Dec.
- One "Join free" line, for non-members only. It has no unsubscribe link, no UTMs and no other marketing (pack §3.8).
- Flow `f8_order_confirmation`: `order_placed` with `order.source` = web, every order, sent straight away,
  `"consent": "transactional"` (not in FLOW_API v1 yet).
- Dashboard: `builder.TRANSACTIONAL` (f8_ only) skips the unsubscribe requirement and blocks any unsubscribe link instead.
  The agents' checks do the same. The preview renderer gained `eq` and sample order data.
- Go-verified across three orders: delivery with free shipping and a member; Click & Collect with custom clubs, a discount
  and customisations; a bare order with no address.
- Questions for Luke:
  1. A transactional send: no consent check, no injected unsubscribe, no quiet hours.
  2. The order fields in `ORDER_FIELDS`: addresses, money as strings, VAT, payment, status URL, pickup.
  3. Push the new flag `has_custom_clubs`.
- Questions for Layton: is Shopify's own order confirmation on? If so, keep one. Switch Klaviyo's T2FKw4 off in the
  same hour F8 goes on. Not built: the pack's Christmas cut-off block (no confirmed dates). Note: the privacy policy still
  shows the old Kingsbury House address.

## 9 Dec 2026: website design pack, plan facts and the address (Layton)

- **Design pack:** Layton shared the new website's design pack, saved at `docs/source/website-design-pack/`.
  Decision: all emails switch to it, replacing the 7 Oct editorial system. That means:
  - Schibsted Grotesk headlines and Atkinson Hyperlegible body text;
  - pill buttons and 20px corners;
  - the dark wordmark on a white header;
  - one green band per email, with fern figures;
  - a dark green footer.
  No course artwork in emails ("doesn't add any value"). F2 goes first.
- **Plan facts, confirmed from the site's plans page (Layton, 9 Dec):**
  - Free: portal access, free shipping over £30, 5% off member portal deals, 1x loyalty points.
  - Annual (£36 a year): 10% off the first order, then 10% off one order every month; 15% off member portal deals; free
    shipping over £10; four free returns a year; one giveaway entry a month; 1.25x loyalty points; partner perks; a +5%
    trade-in valuation bonus after 60 days of membership.
  - So "5% off everything" (Free) is wrong. So are "48 hours' early access" and "instant daily deals", which aren't on the
    site. Live emails affected: F3 e1lo, e2lo and e3lo (the under-£300 offer), and F2 fe1 and fe2. Also in the unpublished
    F4, F8 and F9 builds.
- **Address (Layton, 9 Dec):** Unit 3, Parvaneh Park, Embankment Way, Ringwood BH24 1WL. Every footer currently says "Parvenah".
- The F2 redesign mock-ups and five membership-pass options are on the canvas https://claude.ai/artifact/BFWuvcTpA6DVsZX45SWCpZ
- **Correction drafts (Layton: "do it", 9 Dec):** word-only reviewer corrections for all 8 F3 and all 9 F2 emails, waiting
  for Layton to approve and publish. Swaps in `docs/corrections-2026-12-09-plan-facts.py`.
  - The under-£300 F3 offer is now "join free and earn loyalty points on this basket", with free shipping over £30 and
    5% off portal deals. Free members: "You'll earn loyalty points on this basket".
  - "5% off everything", early access and daily deals are removed. The prize draw becomes the monthly giveaway, without the
    unconfirmed "entered automatically" and "drawn at the start of next month".
  - Benefits now named: 15% off portal deals, 1.25x points and a +5% trade-in bonus. Footer address: Parvaneh.
  - Checked: no wrong claim left in any draft. `rollout.correct` gained the optional "all" pairs.
  - F1 (all 4 emails) done the same way (Layton: "Yes please"). Still to do: F4, F8 and F9, in their builds.

## 9 Dec 2026: F2 rebuilt in the website design pack (Layton: option 4, full-width band)

- `klaviyo/design/build_f2_web.py` replaces build_f2 for the F2 packs (`build_packs.py` imports it as f2).
- The look:
  - compact header: the EG mark and "Evolution Golf" (no logo image);
  - Schibsted Grotesk and Atkinson Hyperlegible;
  - one full-width green band per email, with a fern figure and an on-green panel of rows, holding the email's one button
    (a white pill);
  - the dark footer with contact, socials and Parvaneh Park.
- No artwork. Facts from the plans page. pe5 keeps the RENEWAL sentences, and the text sits above the band, so the old
  "everything below" problem is gone.
- Checked: all 9 split into editor blocks and pass `builder.checks`; the Go render works, including pe5's renews/ends variants.
- Drafts: `rollout.REBUILDS["f2_web"]` (`/review/rebuild/f2_web`) replaces today's F2 word-correction drafts, because the new
  build already carries the corrected facts.
- **9 Dec:** F2 header switched back to the live emails' logo (white, on a green bar). Layton: the pack's EG mark is a placeholder. Drafts from `/review/rebuild/f2_logo`.

## 9 Dec 2026: dashboard simplified (Layton: "consolidate this and make the platform simpler to navigate")

- **Menu:** To do · Performance · Advice · the flows · Brand · Settings.
  - Settings holds: Engine & events, A/B tests, Email library, Theme (old-style emails) and Team.
- **To do** (new home page, `todo.py`, `/api/todo`, `/review/todo`): one priority list, each item with one button, in three groups.
  - Do now:
    - emails to publish on live flows, with plan-fact corrections first;
    - live flows behind the approved build;
    - high QA findings.
  - Next: flows to approve or switch on with Luke; undecided recommendations; failed agent fixes.
  - Waiting on others: F4 and F8, waiting on Luke.
- **Advice** (was Agents):
  - "Start here" shows the top 5, ranked across the manager's brief, QA (grouped by finding) and design. Each has one
    action: approve/later/reject, "Agent drafts the fix", "Not an issue", or preview/build/dismiss.
  - Below that: compliance by flow. The full brief, every finding, design, fix history and the agents' context are folded away.
- **Performance:** All flows overview, renamed. Compare, Monday summary and Roadmap (was Programme) are its tabs.
- **New flows to approve:** out of the menu. Each Evoflows flow page has the button instead: "Review and approve",
  "Re-approve" or "Approval and go-live checks".
- **Brand** (was Brand & media): rebuilt on the website design pack, with a live sample (logo bar, headline, pill, green
  band, footer), the new colours and fonts, and the rules. "Brand theme" became "Theme (old-style emails)" in Settings,
  with a note: its controls don't reach the new-design emails.
- **9 Dec:** F2 Free E1 to E3 rewritten to promote the Annual plan, assuming the reader doesn't know it exists. E1 is the full Free breakdown in one band. E2 is 'Meet the Annual plan', with a Free vs Annual table. E3 is 'Upgrade to the Annual plan and get more'. It's called 'the Annual plan' throughout, and the price never leads. Email cards' 'edited vN' and 'draft vN' tags are replaced by one 'New version ready: review and publish' link. Drafts come from `/review/rebuild/f2_annual_plan`.
- **9 Dec, 11:42:** Layton re-approved F2 Free. The flow now matches the build, but **Evoflows now shows F2 Free as switched OFF** (it was live). F2 Annual is still on. Re-approving a live flow switches it off, so the approve dialog and To do now warn about this, and To do asks for Luke to switch it back on.

## 9 Dec 2026: F3 rebuilt in the website design pack (Layton: "Lets redo f3 now")

- `klaviyo/design/build_f3_web.py`, written to `design/f3web/`. The F3 pack reads it; `build_f3.py` stays, because F4 and the
  translation's collection lists use it.
- **Main button:** "Back to my basket", a green pill under the basket, in every email.
- **Basket:** product cut-outs on mist tiles.
- **Green band** (with the secondary fern-outline button), by path:
  - Annual members: "10% off one order this month".
  - £300+: "Your £X basket · 10% off it when you join the Annual plan before you check out". The £36, renewal and
    no-combining terms go in the band's small print.
  - Under £300: "Join free before you check out · £30 free shipping", with loyalty points on this basket and 5% portal deals.
    Free members get their own band instead.
- **Trolley advice:** Range / Boot / Hills rows, with Range for electric trolleys only, through a new TITLE_SETS entry →
  `has_electric_trolley`. `_electric_only` now runs only on the old markup.
- **Unchanged:** "Good to know" and the Trustpilot link; E3 from Alex stays a plain letter (no header or band).
- **Checked:** all 8 split into editor blocks and pass the checks. A Go render of 8 emails × 4 baskets (electric, push,
  clubs + Free member, a glove) showed the right sections every time.
- **Drafts:** from `/review/rebuild/f3_web`. They replace this morning's F3 correction drafts, which they include.
- **9 Dec, Layton's review of F3:** "before these are put into review agents need to thoroughly check them".
  - Fixed:
    - The under-£300 band led with "£30", which read like a joining fee. It now reads "Free membership: loyalty points on this
      basket, and free shipping from £30".
    - The preview's example baskets didn't match the email's path. Under £300 now previews under £300; £300+ previews £300+.
    - Some emails had a blank gap under the band. Every F3 email now ends: band → Good to know → Trustpilot.
  - **New rule:** after every rebuild, before drafts go to Layton, render every email × every audience it can reach × every
    basket (`scratchpad/reviewpack`) and have a QA agent go through the screenshots and text. Apply its fixes, then draft.

## 9 Dec 2026 — F2 + F3 agent QA, rounds 1 and 2 (Layton: "agents need to thoroughly check them" before review)
- Every email × audience × basket rendered (`scratchpad/reviewpack`), read by a QA agent; round 1 found 37 + 37 issues, round 2 six blockers.
- Round 2 fixes: "cancel any time" → "Cancel from your member portal" (F2 fe2/fe3/pe5, F3 £300+ band); "10% off your first order **on the plan**"
  everywhere in F2; F2 pe4 no longer implies the 10% stacks with trade-in credit; pe5 says "£36 Annual plan"; F3 under-£300 band no
  longer implies joining makes this basket ship free (unconfirmed) and states each fact once; basket items without an image get a mist tile
  (no white gap); `evoflows.py` now fails the build if a pe5 renewal sentence stops matching `RENEWAL`.
- Open for Layton: does joining Free before checkout make *this* basket ship free over £30? £319–£349 baskets save less than the £36 fee
  (the £300 split, or £360?). "Cancel any time" is still in F1 e1, F9 and F4 e2hi (fixed when they move to the new design).
- Drafts: `/review/rebuild/f3_web` (8) and `/review/rebuild/f2_qa` (9).

## 9 Dec 2026 — F1 Welcome in the website design pack (after agent QA)
- E1 leads with free membership (5% off member-only portal deals, free shipping over £30, points) after 2 unsubscribes from 9 sends;
  E2 a Trustpilot "Still deciding?" band; E3 Alex's letter; E4 Free vs the Annual plan. Drafts via `/review/rebuild/f1_web`.
- Confirmed by Layton (9 Dec): non-members earn no loyalty points (points are a membership benefit); the Annual plan's first-order 10%
  has no cap or brand exclusions (the £360 example stands); replies to Alex's emails reach the team.
- Still to confirm before E2 Hardware is ever sent: Klarna Pay in 3 and custom fitting.

## 9 Dec 2026 — F9 After delivery in the website design pack (two agent QA rounds)
- Approved copy kept (set-up, Motocaddy warranty, care tips, 14-day store-credit offer, Alex's review letters); plan facts corrected
  (5% off member portal deals, one giveaway entry a month, no "cancel any time", no "you're in this month's draw"); full Annual plan
  list with the price first; battery advice electric-only, push trolleys get set-up + warranty; no photo spots. Drafts: `/review/rebuild/f9_web`.
- Open for Layton: store credit on the one order or any order in the 14 days before joining (copy follows the published wording);
  mixed orders show the first item's photo; F9 has no exit on refund/return (a question for Luke).

## 9 Dec 2026 — F8 Order confirmation in the website design pack (agent QA)
- Same content as build_f8.py; "What happens next" is the green band (1pm same-day dispatch, or 24 hours for Click & Collect; custom
  clubs 7–14 working days in the band), View your order the one button. Fixed: "5% off everything" join line, "Parvenah" address.
- QA fixes: zero discount/VAT hidden (money arrives as strings; "0.00" is truthy in Go), "Collection" label for Click & Collect,
  opening hours don't wrap, clearer join line.
- Before go-live (Luke): the order fields the template reads (order.items, subtotal, discount, shipping, tax, total, pickup, status_url,
  addresses, payment; FLOW_API v1 lists line_items), money always as strings, has_custom_clubs pushed, transactional send.
  Layton to confirm: does the 30-day return window run from collection for Click & Collect?
- F8 made to order (Layton, 9 Dec): flag from the order tag `custom-ordered`, `club-builder` product tags and the custom clubs
  collections; Step 1–3 band. Layton confirmed: no set lead time for other made-to-order items (a "reply and we'll check" line);
  items ordered in for a customer are special orders (not returnable unless faulty), said first on that version. Open (team):
  mixed baskets ship together or separately; when `custom-ordered` is added; whether Evoflows sends the "it's with us" emails.
- Alex (9 Dec): in-stock add-ons wait and ship with made-to-order items ("Anything else in your order waits and comes with them" added
  to F8's made-to-order band); `custom-ordered` is added later from the hub when he marks the item ordered, so it can't drive F8 at
  checkout — it can trigger an order-updates flow (proposed). Alex's longer-term idea: daily B2B checks / rep updates into the hub.

## 10 Dec 2026 — F4 Cart abandonment in the website design pack (two agent QA rounds)
- Built from F3's approved parts with its own copy (people can get both). E1/E1m plain reminders; E2m member band; E2hi the Annual
  plan with the full list, price first; E2lo the free-membership band. Fixed old claims ("5% off everything, this basket included",
  "Codes section"). Gloves/bags get "Not sure about size or which one to pick?" instead of "tell us how you play".
- Before go-live (Luke): cart_updated events; leave F4 when a checkout starts. Layton: £300 vs £360 split (open since 9 Dec).
- F3 good_to_know gained `lead=False` (F4's second emails); F3 output unchanged.
- 10 Dec (Layton): F4 soft — "5% off if you join as a member and don't need to pay to join; when they join, the member flow
  convinces them to go Annual". Every non-Annual basket (any value) gets the free-membership band in both emails (E1 "It's free to
  join. Become a member and get 5% off member portal deals"; E2 "Before you check out…"); no £300 split; Annual members keep the
  monthly 10%. Asked Layton whether Free's 5% applies to this basket (plans page: member portal deals only).

## 14 Dec 2026 — Free members' 5% first-order code
- Luke (12 Dec): a free join creates a one-use 5% code for that customer (no combining), shown on screen, kept in the portal under
  Codes and sent on `membership_changed` as `data.discount_code`. Layton (14 Dec): Free keeps 5% off portal deals too; no expiry.
  A paid join swaps an unused 5% code for the 10%. The site's footer/blog/pop-up sign-ups now do a free join.
- F2 Free E1 shows the member's own code (`code_band`; markers turned into Go `with` blocks by `_signup_code` in evoflows.py; falls back
  to the plain band when the event has no code). F2 E2: upgrading swaps an unused 5% code for 10%. F1 E1/E4, F3 and F4 bands: "5% off
  your first order as a member. It can go on this basket." plus 5% off portal deals. Free members in F3/F4: code reminder.
- builder.checks allows the one personal-code token in f2_fe1 only (PERSONAL_CODE); public codes are still refused everywhere.
- Drafts: Layton presses "Create the drafts" on To do (rollout.OFFERED `free_5pct_code`; no reviewer token needed), then publishes.
- Agent QA (60 renders): fixed the F3/F4 free-member band contradiction, F2 E1 preview line, one name ("5% first-order code"),
  F1 Way 2 wording, F4 E1's third "free" line. Go render checked with and without a code.

## 14 Dec 2026 — F2 Free E1 one band
Layton asked why the Free welcome draft showed three sections. The with/else fallbacks (plain "5% off portal deals" band when no code) showed as two extra bands in the editor. Now one band; only the code box ("Use this code at checkout" + the code) sits inside `{{ with .Tx.Data.event }}{{ with .data }}{{ if .discount_code }}`. The code chip reads "their 5% code". New To do button: rebuild `free_5pct_code_v2` (f2_fe1 only).

## 14 Dec 2026 — F2 Free E1 no code in the email
Layton: the code lives in the member portal, not in the email. The band now says the code is waiting in the portal under Codes; no code box. Rebuild `free_5pct_code_v3` (f2_fe1).

## 14 Dec 2026 — Free: exclusive portal deals, no 5% on them
Layton: remove "5% off portal deals"; say exclusive deals in the portal. Free = 5% first-order code (in portal under Codes), free shipping over £30, exclusive portal deals, points. Changed F1, F2 (fe1-fe3 compare), F3/F4 bands, F8, F9. QA assistant facts updated (Free £30 is right; no "5% off everything"). One To do rebuild `free_exclusive_deals` (18 emails) replaces the earlier ones.

## 14 Dec 2026 — F3/F4 two 5% bands, not three
free_band carried its own join band that no one could reach (soft_band already shows non-members theirs); the editor showed it as a third section. Removed. Rebuild `free_join_one_band` (7 emails).

## 14 Dec 2026 — Annual portal deals: exclusive, improved (no 15%)
Layton: replace the Annual plan's "15% off member portal deals" with exclusive, improved portal deals. F1, F2 (fe2/fe3, all Annual emails; pe2 big figure "Better"), F3/F4 member emails, F9. QA facts updated. Rebuild renamed `deals_and_bands_14dec` (26 emails, includes the F3/F4 band fix).

## 14 Dec 2026 — editor shows who sees each branch
Layton: the renewal email's branches ran together in the editor. Control tokens now show as labelled chips ("If it renews automatically:", "Otherwise:", "If the details are missing:", "End"); data checks (`with`) stay hidden. Customers were never affected (Go renders one branch). No new drafts needed.

## 14 Dec 2026 — preview says who gets the email
Layton previewed F3 E1 as an Annual member and saw the non-member band. Annual members are routed to e1m/e2m by the flow split (flags.is_annual first), so they never get E1. The editor preview now says "Annual members don't get this email" (worked out from the flow files) instead of rendering it.

## 14 Dec 2026 — full check (independent QA + UX agents)
Emails: F3/F4 Free band leads "Free members get 5% off a first order as a member. Check Codes..." (no promise of a code); labels unified (Joining fee: Free; Free shipping: Over £30; Partner perks: Included; Not included); F1 E2e "Over £50 (£30 for members)"; F1 E4 "A £360 first order: £36 off: your plan paid for"; F1 Way 2 wording; F2 fe3 and F9 rem bands say first order on the plan then one a month; F3 e1m first name in subject; "Not sure which one to pick?"; F9 rem preview "Annual". Editor: Sent to line + preview opens on an audience that gets the email, others disabled; Only if: only for whole-block conditions; branch chips name what they end, "Everyone again:", nested fallbacks worded apart; older drafts can't be approved, versions read "older draft (replaced)", "live now"; banner when previewing an old version; Checks say which version. To do: one Create the drafts button (full_check_14dec) that drafts only emails that differ from live and the open draft; single-email publish items name the email; QA findings older than the email's last change say "rechecking" and drop to Next.

## 14 Dec 2026 — F1 for new Free members
Layton: yes, a footer/pop-up sign-up can be a Free member already when F1 starts, and yes, F9's 14-day store-credit offer still runs. F1 E1 now has a Free-member version (no join pitch; code in the portal; Annual as next step); E2e drops the "Membership: Free to join" row. Rebuild `f1_free_member_14dec`.

## 15 Dec 2026 — F1 open to all members
Layton: open the Welcome flow to all members. Trigger now: subscribed and no orders (member check removed); E4 still non-members only. E1 has three versions (non-member / Free / Annual); E2e shipping row "Over £50 (£30 Free, £10 Annual)"; E1 preheader neutral. Flow change: Layton re-approves F1 on the dashboard (switches it off on Evoflows) and Luke switches it back on. Rebuild `f1_all_members_15dec`.

## 16 Dec 2026: F8 as a transactional flow; re-approve no longer switches flows off (Luke's notes)
- Luke (FLOW_API §19): since 9 Dec a re-push leaves a live flow ON. The dashboard no longer says re-approving switches a flow off; the approve result reports the engine's own `enabled`. F1 and F2 Annual stayed live on 15 Dec.
- Luke (FLOW_API §20): `"consent": "transactional"` is live (order_placed / order_fulfilled only). F8 templates are pushed with `"transactional": true` (every PUT: approve, publish, restore, tests). The flow is still pushed switched off; Luke enables it.
- F8 template: totals read `order.money.*` (2-dp strings; the plain fields are numbers, and comparing a number with "0.00" stopped the render); addresses use `address` (not address1) inside `{{ with }}` (NULL when absent).
- Approving a flow adds any flag its emails read that Evoflows lacks (F8: is_made_to_order, has_custom_clubs) by reading GET /flags and PUTting it back with only the missing ones added.
- F8 tests render from the newest real web order (`"order": "latest"`).
- F8 go-live order (Luke): test, Layton approves, Luke enables and confirms a real confirmation went out, THEN Klaviyo "Order Confirmation - Standard" goes to draft (Shopify's own confirmation is off).
- To do: F4 and F8 no longer shown as "waiting on Luke".

## 16 Dec 2026 (later): F8 after the first real-order test
- Order #31520: Subtotal £149, Discount −£20, Total £149. Shopify's subtotal is already after discounts, so a separate "Discount −£20" line read as if it should come off again. Now a small line under the subtotal: "Includes your discount of £20.00".
- "Test as a customer" sample orders now match Evoflows: numbers plus order.money strings, and addresses with `address` (were bare "£" and no street).
- The editor's Send test on an old (superseded) version now sends what customers get now.

## 21 Dec 2026: reporting dates, F1/F2 content, To do page (Layton's batch)
- Performance "a week behind": the week axis came from Klaviyo's buckets (anchored to the weekday of its last refresh), so Evoflows' Monday weeks were filed one bar back and this part-week counted as finished. Now: always a Monday axis ending this week, Klaviyo buckets moved onto it, a week counts as finished once it has ended (not by the data's read time), and opens/clicks are kept (Compare showed "–" for Evoflows). Review: /mnt/project-files/email-flows/reporting-review-21dec.md.
- F1 E1: the 5% "Way 1" band is gone for non-members and Free members (they saw the offer when signing up). The green band is now "Start with what we know best": electric trolleys, fitting, Approved Used, trade-in. Annual version unchanged.
- F2 Free E1: a tour of the member portal (member deals, instant deals, giveaways, codes) with direct links. Live deals can't be listed until the portal sends them to Evoflows.
- To do: QA findings grouped per email with one short line each; the full finding and suggested change show on the email's page ("Suggested changes").
- QA agent told who gets each email (F4 E1's Annual-member warnings were false: the flow sends Annual members E1 Members). Copy check version 7, so every email is re-read.
- One drafts button: portal_and_start_21dec.

## 21 Dec 2026 (pm): F1 E2 member portal, E3 removed (Layton)
- F1 E2 is now "What's in the member portal", one version per audience: Annual (instant deals, giveaway, member deals, this month's 10%), Free (member deals, 5% code under Codes, instant deals and giveaways shown as Annual extras), not yet members (what the portal holds, join free, the Annual plan).
- F1 E3 taken out of the flow (template no longer built). The flow is now E1, E2 a day later, E4 five days after that (non-members only).
- Real live deals can't be listed in the email until the portal sends them to Evoflows.
- Drafts button: f1_e2_portal_21dec. Then re-approve F1 Welcome on New flows so Evoflows gets the flow without E3 (it stays live).

## 22 Dec 2026: copy check batch (new Claude key; independent agents, since this session can't read the dashboard's list)
- Giveaway row "One entry a month" -> "Entered every month" (entry counts differ by tier in the portal) in F1, F2, F3/F4, F9.
- Join band code note: "Your code shows on screen when you join" (unconfirmed) -> "Once you've joined, your code is in your member portal under Codes."
- F3 Annual E1/E2 preview: "If you haven't used this month's 10% yet, it can go on this basket."
- F3/F4 non-member join band: "Free shipping / Over £30 as a member" (sat next to "free UK delivery over £50").
- F2 Free E1 band: dropped the repeated "Your code is waiting there."
- Dashboard: preview renderer's `or`/`and` follow Go (F4 "Back to my basket" previewed with link "True"); preview audiences read "not a member" inside `all` (F9 reminder offered Annual/Free previews, and the QA agent was told Annual members get it).
- Drafts button: copy_check_22dec.

## 22 Dec 2026: reporting detail (Layton chose dashboard-only items + a Luke message)
- Flow page: "Last week" panel (Mon-Sun dates, against the week before, this week so far); open/click rate weekly charts; "Results by path" table under each Evoflows split; "Not sent: N skipped" on email cards.
- Message for Luke (per-email weekly figures, 7-day period, exit reasons, by=day, people per branch, live portal deals, F8 first name): /mnt/project-files/email-flows/message-to-luke-reporting.md

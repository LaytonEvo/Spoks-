# Handoff — read this first (updated 9 Dec 2026)

Everything below "History" is older context. This section is the current state.

## Where things stand (9 Dec 2026, end of day)
All `EG ·` flows run on **Evoflows** (Luke's engine; contract `docs/source/FLOW_API.md`). The dashboard
(https://flow-dashboard-production-7b2a.up.railway.app, Railway, auto-deploys from `claude/new-session-kmtqg8` in ~4 min) is where
Layton reviews, publishes emails and approves flows. Only Luke switches flows on or off.

| Flow | Design | On Evoflows | Switched on? | Notes |
|---|---|---|---|---|
| F1 Welcome | website pack | 4 emails published (E1 v9 …) | **on** | Rewritten 9 Dec: E1 explains membership and leads with Free (2 of 9 unsubscribed from the old E1) |
| F2 Membership · Free | website pack | 3 published | **on** | |
| F2 Membership · Annual | website pack | 6 published | **on** | Flow structure behind approved build; **don't re-approve** until Luke agrees "option 2" (re-approve keeps a live flow on) — re-approving switches it off |
| F3 Checkout abandonment | website pack | 8 published | **off** | Switched off when re-approved 9 Dec 12:26. **Urgent: Luke to switch on** (no checkout emails go out; Klaviyo's is off) |
| F9 After delivery | website pack | 8 published, flow re-approved | off | Ready for Luke. Ask him for an exit on refund/cancel |
| F8 Order confirmation | website pack | not pushed | — | Built + agent QA'd incl. made-to-order version. Layton to review and approve; then Luke's setup (below) |
| F4 Cart abandonment | website pack (10 Dec, 2 QA rounds) | not pushed | — | Ready for Layton to review/approve; go-live waits on Luke's cart events **and an exit when a checkout starts** |

## How the build works
- Builders `klaviyo/design/build_f{1,2,3,8,9}_web.py` → `python3 klaviyo/build_packs.py` → `python3 klaviyo/evoflows.py build`
  (writes `dashboard/app/evoflows_out/`). **Commit `dashboard/` too**, or the dashboard deploys stale emails.
- Drafts for live/pushed emails: add an entry to `dashboard/app/rollout.py` REBUILDS, push, wait for deploy, then
  `POST /review/rebuild/<name>` (reviewer token). Layton publishes on the flow page (**Publish all new versions**). Approving a
  flow (Approve on Evoflows) pushes the flow definition and **lands it switched off**.
- Shared green band: `band()` in `build_f2_web.py` — puts "off" into the big figure ("5% off"); every kicker says who it's for
  ("Become a free member and get", "Join the Annual plan and get", "As an Annual plan member, you get").
- Checks: dashboard `builder.checks`; Go render harnesses in the session scratchpad (gof3/gof8/gof9) run the real template engine.

## Standing rules added 9 Dec (Layton)
- **Agents QA every email × audience × basket before drafts reach Layton**, using `docs/email-qa-checklist.md` (reader's view
  first: explain anything named before asking, every CTA makes sense, every email gives value, full benefit list, consistent trust).
- Never "pays for itself" / "membership back"; never "cancel any time" (cancel from the member portal); Free's 5% is off **member
  portal deals**, never "off everything"; giveaway, not "prize draw"; Trustpilot 4.8 from 636 reviews (update if it moves).
- Non-members earn no points; the Annual plan's first-order 10% has no cap; replies reach the team; both plans join from the
  members page; product photos on white (no grey tiles, no blend modes).
- F8: items ordered in for a customer are special orders (not returnable unless faulty); no set lead time for non-club made-to-order items.

## Remaining work
**Luke**
1. Switch **F3** back on (urgent) and **F9** on; switch off the matching Klaviyo flows in the same hour.
2. Option 2: re-approving a live flow keeps it on (then re-approve F2 Annual).
3. F9: exit the flow when an order is refunded or cancelled.
4. F8: the order fields it reads (order.items vs FLOW_API's line_items, subtotal, discount, shipping, tax, total, pickup,
   status_url, addresses, payment), money always as strings, transactional send (no consent check/unsubscribe/quiet hours),
   flags `has_custom_clubs` (+ club-builder product tag) and `is_made_to_order` (order tag `custom-ordered`, club-builder, custom
   clubs collections). Switch off Klaviyo "Order Confirmation - Standard" in the same hour; check Shopify's own confirmation is off.
5. F4: cart_updated events. Whether membership_changed events arrive (F2 has had no entries).

**Layton**
1. Review and approve **F8** (dashboard: F8 Order confirmation; Basket "Made to order" for that version).
2. Answered by Alex (9 Dec): in-stock add-ons wait and ship with the made-to-order items (now in F8); `custom-ordered` is added
   later, from the hub, when Alex marks the item as ordered — so F8 at checkout only catches custom clubs (club-builder / custom
   collections). Decide whether to build the **order-updates flow** (below).
3. F9: store credit applies to any order in the 14 days before joining (copy follows the published wording) — confirm; mixed-order
   product photo shows the first item — OK?; do the 3 Motocaddy accessories fit every Motocaddy trolley sold?
4. F8: does the 30-day return window run from collection for Click & Collect?
5. Decisions still open from F3: the £300 split vs the £36 fee (£319–£349 baskets save less than £36).

**Build (Claude)**
1. F4 done 10 Dec (Layton to review). Next candidates: F10 Cross-sell (runs on the existing order trigger), then F6/F12/F13 once
   Luke has back-in-stock and daily (time-since-order / engagement) triggers; F5 needs product-view events.
2. **Order updates for made-to-order items** (proposed 9 Dec, needs Layton's go-ahead and Luke's trigger on an order tag being added):
   email 1 when `custom-ordered` is added ("we've ordered it from the manufacturer"), email 2 when a tag such as `arrived-in-store`
   is added ("it's with us: sent out / ready to collect"). Later (Alex's idea): daily B2B portal checks / rep updates feeding the
   hub's outstanding orders, so the flow updates customers automatically and saves calls and emails.
3. Re-check the F9 accessory picks are in stock before each re-publish.
4. Polish left from QA (non-blocking): band rows that wrap at phone width; F3 E2 advice blocks in three formats.

---

## History

# Handoff — 29 Sep 2026

## Where we are
- Phase 0 done for Spoks (`docs/00-spoks-capabilities.md`). Spoks can build flows but not good designs; Components/Canva routes failed.
- Platform research + decision doc: `docs/Evolution Golf - Email platform decision.pdf` (+ .docx), notes in `docs/research/`.
- Klaviyo bill is **£250/month**. Decision: **stay on Klaviyo short term.**
- Klaviyo's own MCP can read flows and create templates/universal content, but **cannot create flows**.
- Layton has connected **Windsor.ai** (Shopify + Klaviyo sources) and added the Windsor MCP to Claude. Windsor's Klaviyo connector
  claims to create flows in **Draft** from a definition (trigger = metric event or list; steps = time-delay, send-email, send-sms,
  conditional-split, linked by temporary_id) and to change flow status. Limits (from Klaviyo's beta create-flow API it wraps):
  no segment triggers, no A/B, structure not editable after creation, ~100 creations/day.

## Next task: Windsor test on ONE flow
Build **EG · F3 Checkout abandonment · Trolleys (TEST)** in Klaviyo as a Draft, per Build Pack §3.3 (Trolleys path):
- Trigger: Checkout Started; trigger filter $value ≥ 30 (if supported).
- Flow filters: Placed Order zero times since starting this flow; (bounce/in_abandon_flow filters if supported — note gaps).
- Trolley routing: conditional split on the event's Collections property (Route B, pack §2.1) — trolley collection names are
  [CONFIRM]; read a real Checkout Started event's properties via the Klaviyo MCP (get_events) to get exact values. flow_cat tags are not
  yet on products.
- Steps: 1h delay → E1 "Basket saved" → 1 day then 09:30 → member split (MemberTier / Shopify tags `Free`,`Club`,`Evolution Pro`,
  `Evolution Annual` — check how they appear in Klaviyo) → E2 / E2m → day-2 18:00 → SMS consent split → SMS 1 → day 3 09:30 → E3 (from Alex).
- Email content: verbatim pack copy; `[CONFIRM: …]` left visible; smart sending ON; no coupons on this path.
- Prefer creating branded HTML templates with the Klaviyo MCP and attaching them; if Windsor can't attach templates, record how content
  must be set and tell Layton.

## Report back to Layton
Flow link, what Windsor could and couldn't set (splits, time-of-day, filters, templates, smart sending, SMS), every deviation from the
pack, and a recommendation on building the other flows this way. Then stop.

## Windsor `create_flow` — confirmed schema (29 Sep, via list_actions)
- Windsor accounts connected: **Shopify only — Klaviyo not yet connected** (Layton to add it in Windsor).
- Trigger: `metric` (metric_id + optional `trigger_filter`) or `list` (list_id). No segment trigger.
- Flow-level `profile_filter` (optional).
- Steps: `time-delay` (unit minutes/hours/days/weeks — **no time-of-day "send at 09:30"**), `send-email` (**template_id of an existing
  Klaviyo template**, `from_email`, `from_label`, `subject_line`, `smart_sending_enabled`), `send-sms` (inline body),
  `conditional-split` (`profile_filter`, next_if_true / next_if_false). **No trigger split, no update-profile-property step, no A/B.**
- Created in Draft. `update_flow_status` exists (draft/manual/live) — **never call it.**
- So: templates via the Klaviyo MCP (`create_email_template`), then Windsor `create_flow` referencing them. Per-email sender
  ("Alex at Evolution Golf") IS possible. Category routing must use the metric `trigger_filter` (one flow per path) because splits are
  profile-only.

## F3 Trolleys (TEST): status 29 Sep 2026

- Klaviyo templates created (CODE editor, drafts): E1 `THeprK`, E2 `WqkQJ7`, E2m `WS7nDW`, E3 `Sf6hhp`.
  Source: `klaviyo/templates/` (generator `klaviyo/build_templates.py`). E1 test-rendered OK in Klaviyo.
- Flow definition ready: `klaviyo/flows/f3-trolleys-test.json` (Windsor `create_flow`, account `SiyYRR`).
- **Blocked:** Windsor rejected `execute_action`: write actions are disabled for the Windsor user.
  Layton to enable under Windsor Settings > API Access ("Enable write actions for Claude, ChatGPT & API"), then re-run with that JSON unchanged.
- Unverified filter shapes (first attempt will tell): `$value` `greater-than-or-equal` in trigger filter; `MemberTier` `existence/exists` split.

## 29 Sep 2026 (later): paused building, working on design + content first (Layton's call)

- Decisions: promote the £36/yr Evolution Golf Membership in abandonment emails; evolve the current email look
  (don't redesign); imagery = Shopify product photos + existing Klaviyo images + Layton's lifestyle photos;
  review via preview page + copy deck.
- Copy deck (Claude Doc): https://claude.ai/code/artifact/d7f53e2a-2546-4994-8ae6-bf64cfc72477 (F3 Trolleys E1/E2/E2m/SMS/E3, facts table, open questions).
- Hero product for mock-ups: Motocaddy 2026 M1 DHC Standard Lithium, £799 (gid://shopify/Product/8502252830978).
- Blocked for design previews: sandbox can't fetch d3k81ch9hvuctc.cloudfront.net (Klaviyo images), cdn.shopify.com, evolutiongolf.co.uk.
- Next: master email design (evolved from live template XhSB6r) + preview page, after copy sign-off.
- Design options preview (A Clubhouse / B On the course / C Letter, on F3 Trolleys E1): https://claude.ai/artifact/9KL6Zw1qgmFaJMxWe5pt2u
  Source: `klaviyo/design/build_options.py` + `preview_template.html` (needs the scratchpad image folder; images: logo 07b49b80…, roundel 4aa15d13…, lifestyle 648eead5…).
  Brand gold from the logo: #B2893F (pack's #F1DA01 yellow isn't in any live asset). M1 DHC main Shopify photo carries a "FREE GIFT" badge.
- **Design B chosen** (29 Sep). F3 Trolleys E1/E2/E2m/E3 built in B: `klaviyo/design/build_f3_b.py` + `f3_b_template.html`
  → preview (same URL as above, v2) and live-URL HTML in `klaviyo/design/f3-b/<email>-<slots|now|none>.html`.
  Image slots: H1 E1 hero (stop-gap 490px), V1 E1 video still (needed), H2 E2/E2m hero (stop-gap: M1 folded product shot),
  M1 E2 membership still-life (stop-gap "member access" image, shows The Open logo — rights?), A1 Alex headshot (needed, optional), P1 dynamic product photos (badge-free).
  Every email works in "none" mode (no new images). Not yet created in Klaviyo.
- **Layton's copy answers (29 Sep, in the copy deck):** member 10% applies to trolleys and to a basket already waiting;
  Klarna + Clearpay confirmed; members link https://evolutiongolf.co.uk/pages/members-page; warranty line only for Motocaddy
  (Klaviyo `{% if …vendor == 'Motocaddy' %}`); no in-house videos → link to YouTube search (V1 slot dropped);
  Trustpilot 4.8 / 611 (re-check quarterly); battery range advice OK; info@ read daily; batteries/chargers not in trolley flow
  (removed from `klaviyo/flows/f3-trolleys-test.json`). Still open: trade-in quote URL + accepted brands; which free-delivery threshold for other flows.
  To verify at build: Klaviyo accepts `|urlencode` and `product.vendor` on the Checkout Started line items (render API).

## 29 Sep 2026 (latest): F3 Trolleys draft flow built
- Flow UXsJ3d (draft) + master templates Sc4LsT / VC22MY / W3wixR / VjRZzQ. Full details and the UI to-do list: `docs/03-build-log.md`.
- Flow definition: `klaviyo/flows/f3-trolleys.json` (MemberTier split uses `existence` / `is-set`).

## 29 Sep 2026: read-only flow dashboard (Phase 1)
- App in `dashboard/` (FastAPI + vanilla JS). Reads Klaviyo flows, per-message performance (30d/90d/12m), renders emails
  with an example basket, runs rule-based checks, Claude reviews (`claude-opus-5-5`, structured output), team notes. Never writes to Klaviyo.
- Runs on saved test data (`dashboard/fixtures/`, 18 flows + 90-day report) until `KLAVIYO_API_KEY` is set. See `dashboard/README.md`.
- Not yet deployed. Needs: Klaviyo read-only private key, dashboard password, Anthropic API key (reviews), Railway service with a /data volume.
- Unverified until first live run: Klaviyo `revision` (default 2025-10-15) accepting `additional-fields[flow]=definition`; review call (no API key here to test).
- **Deployed on Railway** (29 Sep): project `evolution-golf-flow-dashboard` (8526c94b-…), service `flow-dashboard` (7266a04c-…),
  root `/dashboard`, volume `dashboard-data` at `/data`, deploys from branch `claude/new-session-kmtqg8`.
  URL: https://flow-dashboard-production-7b2a.up.railway.app (login user `evolution`; password is the `DASHBOARD_PASSWORD` Railway variable).
  Runs on saved test data until `KLAVIYO_API_KEY` (and optionally `ANTHROPIC_API_KEY`) are added in Railway → service → Variables.

## State at end of 7 Oct 2026
- Drafts page packs (none created in Klaviyo yet unless Layton approved): f1-welcome-v3 (+ E1 button A/B variant e1b), f2-free, f2-annual,
  f3-checkout (member / £300+ / under £300), f9-after-delivery (Hardware / Everything else, membership credit offer).
- Design: editorial system (klaviyo/design/README.md). Builders: build_f1/f2/f3/f9.py → build_packs.py → dashboard/app/drafts/.
- Copy docs: F1 e33d175e…, F2 08bb8a0b…, F3 v2 f283f33b…, F9 4bcfe548… (claude.ai/code/artifact/<id>).
- Photos to come: F9 C1, C2, X1. Motocaddy/PowaKaddy registration links to verify by clicking.
- Next: F5 (F4 held: Added to Cart tracking looks broken). F10 early cross-sell folded into F9.

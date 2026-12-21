# Giggle's Tech: project notes

The working notes behind the shop demo: decisions made, open questions and how to change things.
Last updated: 21 December 2026.

## Links

- **Live demo:** https://fith-g1ggle.github.io/giggles-tech-demo/
- **Repo:** https://github.com/FiTH-g1gGLe/giggles-tech-demo (public)
- **SEO keyword research:** `seo/keywords-uk.json` and `seo/README.md`

## Stages

1. **Demo website:** done.
2. **Supplier pitch and open questions:** next.
3. **Business admin, legal pages, hosting, then the real WordPress + WooCommerce shop.**
   - Admin: WooCommerce plus a small plugin of our own. That plugin also turns spec tables into product data for Google.
   - SEO: Rank Math.
   - Data: Google Search Console through Composio.
   - Hosting: not wpbuzz, which is too slow.

## Decisions

- **Apps:** the Google Play Store, Plex and Kodi work on the Android boxes (owner confirmed 21 Dec 2026), so say so. The Mira runs Linux and has none of them. Never claim or hint that Netflix, Disney+ or similar work, and don't show their logos. The owner doesn't want a warning about them on the site either, so just leave them out. Mention Kodi only as an app that works, never "kodi box" or "fully loaded". Don't use the HD streaming (Widevine) claim. Say "Android boxes", not "Android TV".
- **Copy style:** plain facts, no slogan headings, no "real person", no setup time until it has been timed. Each product page has its own layout and its own questions. The owner's own experience goes in the [Your words here] boxes.
- **Reviews:** no example ratings anywhere. One blank sample shows the layout. This replaces the older note below.

- **Wording:** call the shop an "Amiko specialist", never "partner" or "distributor". Use "authorised" only once confirmed in writing. Say "Genuine Amiko products", not "Official".
- **No personal information about the owner** on the site: no about-me page, no photo, no story.
- **Look:** clean and light. Orange `#FF5A1F` on black and white, with the Archivo font. Logo: the angular G with a slash, and the GIGGLE'S TECH wordmark.
- **Amiko logo:** fine for the demo. The live site needs written permission and an official logo pack.
- **IPTV:** mention it only in specs. Never say "free channels", "fully loaded" or "kodi box".
- **Mira X-5200 BT:** sell it as a light, quick Linux box with no bloat, not on its IPTV features.
- **Reviews (older note):** never show "Verified buyer" on demo reviews, because fake reviews are illegal in the UK.
- **Icons:** Tabler Icons (MIT licence, `npm i @tabler/icons`), outline style, stroke width 1.75, mapped in `tools/icons.json`. Don't use Icons8: the account is on the free plan and the CDN is blocked.
- **Payment logos:** built by `tools/paylogos.py` from Simple Icons (CC0), with a drawn Mastercard mark.
- **Example products:** two "[Example]" placeholder boxes stay in the shop for now. Kept on purpose for now.
- **Phone footer:** two columns (Help and Shop), with the small print in one row. Computers and tablets show four columns.
- **Shop menu:** Android boxes, Linux boxes, Streaming sticks, Remotes and accessories. The links open `Shop.html?type=android|linux|stick`.
- **Ask us panel:** opens from the header, the phone menu and "Ask us first" on product pages. No floating chat button, because it covers the product on phones. WhatsApp number, email and reply time are placeholders.
- **Delivery date:** worked out by `gtArrive()` in each page: [2pm] cut-off, up to 2 working days, skips weekends and England and Wales bank holidays to the end of 2027. Cut-off and speed are examples.
- **Price box:** always says no channels or subscriptions are included. The Trustpilot slot stays a placeholder until there are real reviews.
- **Link previews:** page descriptions are in `DESC` in `build.py`; the picture is `img/share.png`.
- **Accessories:** `Accessories.dc.html` and "Goes well with" on product pages. All accessories and prices are examples. The list for search is `gtAcc()`.
- **Stock labels:** the two "[Example]" products show what pre-order and out of stock look like.
- **Tablet header (761 to 1023px):** uses the phone-style menu button.

## Still to do on the demo (optional)

- Two product cards per row on the phone shop page.
- Better feature photos on product pages: the box in use rather than packaging shots.
- Remove the old "Version 1" boards from the Claude canvas when tidying up.

## How the files fit together

- `workshop/pages/*.dc.html`: the source pages, in Claude Design format. Edit these, never the `.html` files in the root.
- `workshop/pages/canvas.json`: the board layout for the Claude app version.
- `workshop/build.py`: turns the source pages into the website in the repo root. Run `python3 workshop/build.py`.
- `workshop/gt-runtime.js` and `morphdom.min.js`: the small script that makes the static pages interactive.
- `workshop/tools/assets.txt`: image list, one line per image: blob id, sha256 and file extension. Images live in `img/<blobid>.<ext>`.
- `workshop/tests/`: `check_links.py` and `check_buttons.py`. Start a server in the repo root first with `python3 -m http.server 8765`.
- `seo/`: the keyword research and the page plan.
- `licenses/`: licence files for the icons and logos.

## Adding a new image

1. Upload it to the Claude artifact with `upload_asset`. You get back a `/_blob/<id>`.
2. Use that path in the `.dc.html` page.
3. Copy the file to `img/<id>.<ext>`.
4. Add a line to `tools/assets.txt`: `<id> <sha256> <ext>`.

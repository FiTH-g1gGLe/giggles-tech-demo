# Giggle's Tech: shop demo

A clickable demo of the planned Giggle's Tech online shop for Amiko TV boxes.

**This is not a live shop.** Prices, ratings and reviews are examples, nothing can be bought, and no details you type are sent anywhere.

## Pages

- `index.html`: home page
- `Shop.html`: all boxes, with search, filters and compare
- `Product*.html`: one page per box
- `Compare.html`, `Setup.html`, `About.html`
- `Basket.html`, `Checkout.html`, `Confirmed.html`, `Account.html`, `Emails.html`

## How it works

Plain HTML pages with a small script (`gt-runtime.js`) that handles the interactive parts. It uses [morphdom](https://github.com/patrick-steele-idem/morphdom) (MIT licence). Hosted with GitHub Pages.

Amiko names, logos and product images belong to their owners and are shown here for discussion with Amiko only.

## Icons and logos

- Interface icons: [Tabler Icons](https://tabler.io/icons), MIT licence (see `licenses/`).
- Payment logos: shapes from [Simple Icons](https://simpleicons.org), CC0. Visa, Mastercard, American Express, Apple Pay, Google Pay and PayPal are trademarks of their owners, shown as accepted payment methods.

## For whoever works on this next

The build tools and notes are in `workshop/`. Start with `workshop/NOTES.md`. Edit `workshop/pages/*.dc.html`, then run `python3 workshop/build.py` to rebuild the site.

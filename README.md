# The Blue Heron website 2.0

Plain HTML, CSS and JSON. No frameworks. This is the development copy; the live
site is a separate repo and is not touched by anything here.

## How it works
- `data/` is the content you edit (menu, hours, reviews, phone, links).
- `src/` is the page layout. You rarely need to touch it.
- `docs/` is the finished website that GitHub Pages serves. It is generated.
- `scripts/build.py` turns data + src into docs.

## Update the menu
1. Edit `data/menu.json`.
2. Run `python3 scripts/build.py`.
3. Commit everything that changed (including `docs/`).

## Other common edits
| To change | Edit |
|---|---|
| Hours, phone, email, address, social links | `data/site.json` |
| Cheap Date Night price, dates, dishes | `data/cheap-date.json` |
| Reviews | `data/reviews.json` |
| Drive times on the Visit page | `data/visitors.json` |
| Page wording | files in `src/pages/` |
| Colors and fonts | `docs/assets/css/site.css` (top of file) |

Always run `python3 scripts/build.py` afterward.

## Photos
Drop files into `docs/assets/photos/` with these exact names and the site uses
them automatically after a build:
- `hero.jpg` big banner background
- `about.jpg` photo beside the home page intro
- `og.jpg` image shown when the site is shared on social media

Keep photos under about 400 KB each (resize before uploading).

## See it on your computer
```
python3 scripts/build.py
cd docs
python3 -m http.server 8000
```
Open http://localhost:8000

## Put it on GitHub Pages
Repo Settings, Pages, "Deploy from a branch", branch `main`, folder `/docs`.

## Going live later
While `"indexable": false` in `data/site.json`, every page tells search engines
to stay away. The separate `"showDraftBanner"` setting controls whether the
visible draft notice appears; it can be hidden on the preview while the preview
remains no-indexed. That keeps this copy from competing with the live site.
When you switch over: set `"indexable": true`,
confirm `siteUrl`, add the closing time to `hours.schemaCloses` (for example
`"21:00"` format is 24 hour), rebuild, and publish.

## Before launch checklist
- Cheap Date Night dates in `data/cheap-date.json` are old. Update them.
- Confirm drive times in `data/visitors.json`.
- Add photos.
- Decide how reservations work (phone and email only right now).
- Private events is an email link; there is no form yet.

## Square
Future Square connections go in `square/`. Never put access tokens in this repo.

### BH-004: Launch gift cards

1. In Square Dashboard, enable online eGift cards and copy the restaurant's public order URL.
2. Open that URL in a signed-out browser and verify the merchant and checkout.
3. Set `giftCardsUrl` in `data/site.json` to that exact public URL (no tokens).
4. Run `python3 scripts/test_gift_cards.py`, then `python3 scripts/build.py && python3 scripts/build.py --check`.
5. Preview the homepage, navigation and gift card landing page on desktop/mobile.
   Test both Square buttons without submitting payment. In GA4 DebugView,
   confirm `gift_card_purchase_click` and the appropriate `link_location`.
6. Commit generated `docs/` changes with the configuration, review and publish.

The feature is omitted from generated navigation and pages while the URL is
null. Never publish a test URL. If disabling after launch, also remove the old
generated `docs/gift-cards/index.html` file before committing.

### Seasonal gift card campaigns

Evergreen copy lives in `data/gift-cards.json`. Add approved seasonal campaigns to
`data/gift-card-campaigns.json` with explicit inclusive ISO dates, label, headline and copy.
The first matching record wins; keep campaigns nonoverlapping. The initial Christmas
2026 window is proposed, November 15–December 25. After the end date the next build
removes the seasonal block, while the evergreen page and checkout URL stay unchanged.
No discount or other offer is implied. Run builds using Mountain local dates.

The gift-card build workflow tests and generates review artifacts on demand and daily
once merged into the default branch. It deliberately does not commit or deploy output.
Review and publish regenerated docs separately; automatic live rollover requires an
approved production deployment workflow. Do not use synthetic checkout links in data/site.json.

# The Blue Heron — Website design system

Reference: `src/pages/home.html` (generated as `docs/index.html`).
Shared stylesheet: `docs/assets/css/site.css`. Shared header, navigation,
footer and metadata: `src/layout.html`.

## Reuse first

- Preserve Lexend, navy/ivory/sky/gold palette and the existing CSS custom properties.
- Use `hero` for primary page hierarchy; `hero compact left` for interior pages, as on Visit and Private Events. Use `eyebrow`, `h1`, `lead`, `btn-row` and existing button variants.
- Use `section`, `section white`, `container`, `split` and `split single` for content and alternating surfaces.
- Use `section-title`, `section-sub`, `cards`, `card`, `h3` and `more` for grouped content.
- Reuse `band` / `band-grid` for facts; `info` / `info-grid` for dark information sections; `cta` for a final action.
- Reuse responsive breakpoints, spacing, image treatment and review markup from the existing stylesheet and homepage.
- Do not add page-specific CSS, fonts, colors, or layout structures when a shared component already solves the problem. Introduce an intentional shared component only after review.
- Preserve source templates and data-driven generation. Do not hand-edit generated HTML.
- Review desktop and mobile against the homepage before approving a release.

## RC2 scope

The six Behind the Heron page templates reuse these existing patterns. RC1 remains at `feature/behind-the-heron`. The RC2 branch is review-only; no production deployment is authorized. Placeholder owner illustrations and provisional copy remain subject to approval.

# BH-REL-001 RC2 — deployment hold
Both supplied commits reconciled. Preserve existing static architecture.

## Deploy only after founder approval and QA
1. Record actual live branch, commit, Pages settings and custom domain; export live backup.
2. Copy contents of site/ (including .nojekyll) into a local staging checkout. Preserve actual CNAME; no DNS changes. Do not publish staging publicly without approval.
3. Serve site/ with a local HTTP server. Test all pages at 375, 768, 1440 px, keyboard navigation, contrast, external images, contact links and structured data. Confirm menu and hours with management.
4. After approval merge into existing publishing branch and verify live URLs.

## Publishing
Open editor/index.html locally. Load site/cheap-date-nights/data/cheap-date-menu.json, edit, validate, preview and download replacement. Save original for rollback. Set active true and validThrough to the final service date. Replace JSON at the same path through an authorized GitHub commit. No direct authenticated publishing. November 18–19 menu is retained but paused. Dinner menu uses data/menu.json; dedicated menu page also has static fallback that must be updated when dinner menu changes.

## Rollback
Revert release commit or restore actual predeployment backup. For promotion rollback revert JSON commit or restore saved original. Both supplied source ZIPs are included in rollback/; neither is a verified current live snapshot.

## Decisions and limits
Production home and promotion retained; supplementary static pages integrated from development. Singular promotion URL redirects to plural production path. Removed draft banners and unverified drive times. Private events remain inquiry-only; reservations remain phone/email. No invented closing time. External photos, browser rendering and formal accessibility remain unverified. Editor handler tests use Node DOM stubs, not a browser. No deployment or expenditure.

# scta-theme

The shared look of scta.info, used by scta-catalogue and scta-docs (and any later scta.info app).
Read `README.md`, and `../CLAUDE.md` for the ecosystem.

## Rules

- A change here changes every app. After editing, run the tests here and in the apps that use it
  (`../scta-catalogue`, `../scta-docs`), and look at a page of each.
- The theme is self-contained: no web fonts, images, external CSS or JS. It is inlined into pages,
  including ones proxied through scta-api.
- New colours or sizes become `--scta-*` tokens here, not literals in an app.
- `site.json` links are site paths (`/docs/`) or full URLs; never a localhost origin. Local ports are
  handled by `SCTA_SITE_ROUTES`.
- Keep the class names stable (`scta-header`, `scta-mast`, `scta-prose`, ...): apps' templates use them.
- Git: public at github.com/scta/scta-theme (since 2026-12-05).

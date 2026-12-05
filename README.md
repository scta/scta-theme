# scta-theme

The shared look of scta.info. scta.info is assembled from several apps behind Traefik
(scta-catalogue for `/` and `/resource/...`, scta-docs for `/docs` and `/community`, scta-api for
the APIs); this package makes them look like one site.

| File | What |
| --- | --- |
| `src/scta_theme/scta-theme.css` | Design tokens (`--scta-*` custom properties) and shared components: header, footer, buttons, cards, sections, masthead, pager, property tables, panels, long-form prose. |
| `src/scta_theme/site.json` | The site's name and tagline, the header navigation, the footer columns. |
| `src/scta_theme/templates/scta_theme/layout.html` | The page layout: head with the CSS inlined, header, `main` block, footer. |
| `src/scta_theme/templates/scta_theme/mark.html` | The SCTA mark (the open book of the logo) as inline SVG. |
| `src/scta_theme/__init__.py` | `install(env)` for a Jinja2 environment; link resolution. |

## Use it

```bash
.venv/bin/pip install -e ../scta-theme
```

```python
import scta_theme
scta_theme.install(env)            # a jinja2.Environment (or Jinja2Templates(...).env)
```

```jinja
{% extends "scta_theme/layout.html" %}
{% block title %}Page title{% endblock %}
{% block style %}/* this page's layout, using the --scta-* tokens */{% endblock %}
{% block main %}...{% endblock %}
```

Context: `origin` (the page's public origin; `""` gives root-relative links, right for a static site
on scta.info) and `nav_current` (the label of the active nav item). Links in `site.json` go through the
`site_href` filter.

## Links across apps

`site.json` links are paths on the one public site (`/resource/scta`, `/docs/`). In production every app
is on scta.info, so the path is enough. Locally each app has its own port, so set `SCTA_SITE_ROUTES` to
send path prefixes to the right app (longest prefix wins):

```bash
SCTA_SITE_ROUTES="/docs=http://localhost:8030,/community=http://localhost:8030"
```

## Rules

- **Change tokens, not app CSS.** Colours, fonts, widths and radii are `--scta-*` variables. App CSS lays
  out its own pages with the tokens and the `scta-` components, and adds no new colours.
- **No web fonts, no images, no external CSS.** Catalogue pages reach readers through the scta-api proxy,
  which forwards only `/resource/...`, so the theme must be complete when inlined.
- **Header and footer come from `site.json`.** Change a nav link there and every app gets it (after it
  updates the package).
- **Keep the identity:** ink and charcoal from the first scta.info, wide-spaced uppercase labels
  (`.scta-eyebrow`, `.scta-band`), serif reading text, and only the manuscript's rubric red and lapis blue
  as accents.

## Tokens

| Token | Use |
| --- | --- |
| `--scta-ink` `#121417` | header, headings, the caption band |
| `--scta-charcoal` `#282e34` | footer, dark sections (the old site's slate) |
| `--scta-paper` / `--scta-parchment` | page background / quiet bands (mastheads, alternating sections) |
| `--scta-rubric` `#9e3128` | the accent: eyebrows, primary buttons, the header rule |
| `--scta-lapis` `#2b4c80` | links |
| `--scta-serif` / `--scta-sans` / `--scta-mono` | reading text / labels and navigation / ids and code |

## Tests

```bash
.venv/bin/pytest
```

On GitHub at [scta/scta-theme](https://github.com/scta/scta-theme). Apps could depend on
`scta-theme @ git+https://github.com/scta/scta-theme@<tag>` instead of a local editable install (none does yet;
scta-catalogue packs the theme into its image with `scripts/build-image.sh`).

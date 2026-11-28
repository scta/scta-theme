"""The shared look of scta.info: one theme for every app (scta-catalogue, scta-community2, ...).

An app gets the theme by calling `install(env)` on its Jinja2 environment and extending
"scta_theme/layout.html". The layout inlines the CSS (no assets needed), and builds the header and
footer from site.json.

Links in site.json are paths on the one public site ("/resource/scta", "/docs/"). In production every
app is on the same origin, so a path is enough. Locally each app runs on its own port; set
SCTA_SITE_ROUTES to send path prefixes to the right one, e.g.
    SCTA_SITE_ROUTES="/docs=http://localhost:8030,/community=http://localhost:8030,/api=http://localhost:8010"
The longest matching prefix wins; paths with no match use the page's own origin (the `origin` variable
in the template context, "" for root-relative links).
"""
import json
import os
from functools import cache
from importlib.resources import files

from jinja2 import ChoiceLoader, Environment, PackageLoader, pass_context
from markupsafe import Markup

__version__ = "0.1.0"

PACKAGE = files(__name__)


@cache
def css() -> str:
    return (PACKAGE / "scta-theme.css").read_text()


@cache
def site() -> dict:
    return json.loads((PACKAGE / "site.json").read_text())


def parse_routes(spec: str | None) -> list[tuple[str, str]]:
    """'/docs=http://localhost:8030,/api=http://localhost:8010' -> [(prefix, origin)], longest first."""
    routes = []
    for part in (spec or "").split(","):
        if "=" in part:
            prefix, origin = (s.strip() for s in part.split("=", 1))
            if prefix.startswith("/") and origin:
                routes.append((prefix, origin.rstrip("/")))
    return sorted(routes, key=lambda r: len(r[0]), reverse=True)


def resolve(href: str, origin: str = "", routes: list[tuple[str, str]] | None = None) -> str:
    """A site link as a URL: full URLs and fragments unchanged; paths on the routed or own origin."""
    if not href.startswith("/"):
        return href
    for prefix, routed in routes if routes is not None else parse_routes(os.environ.get("SCTA_SITE_ROUTES")):
        if href == prefix or href.startswith(prefix.rstrip("/") + "/") or href.startswith(prefix + "#"):
            return routed + href
    return origin.rstrip("/") + href


def install(env: Environment, routes: str | None = None) -> Environment:
    """Add the theme to a Jinja2 environment: its templates (under scta_theme/), the globals
    `theme_css` and `site`, and the filter `site_href` (uses the context's `origin`)."""
    table = parse_routes(routes if routes is not None else os.environ.get("SCTA_SITE_ROUTES"))
    loaders = [env.loader] if env.loader else []
    env.loader = ChoiceLoader([*loaders, PackageLoader(__name__, "templates")])
    env.globals["theme_css"] = Markup(css())
    env.globals["site"] = site()

    @pass_context
    def site_href(ctx, href: str) -> str:
        return resolve(href, ctx.get("origin", "") or "", table)

    env.filters["site_href"] = site_href
    return env

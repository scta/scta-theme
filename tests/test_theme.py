import re

from jinja2 import DictLoader, Environment

import scta_theme


def render(source: str, routes: str = "", **ctx) -> str:
    env = scta_theme.install(Environment(loader=DictLoader({"page.html": source}), autoescape=True), routes=routes)
    return env.get_template("page.html").render(**ctx)


PAGE = '{% extends "scta_theme/layout.html" %}{% block title %}T{% endblock %}{% block main %}<p>hi</p>{% endblock %}'


def test_layout_renders_header_footer_and_inline_css():
    html = render(PAGE, origin="https://scta.info", nav_current="Docs")
    assert "<title>T · SCTA</title>" in html
    assert "--scta-rubric" in html  # theme inlined
    assert "<link rel=\"stylesheet\"" not in html  # no assets
    assert '<a href="https://scta.info/docs/" aria-current="page">Docs</a>' in html
    assert '<a href="https://scta.info/resource/scta">Browse</a>' in html
    assert 'href="https://secure.qgiv.com/for/givescta/" class="scta-nav-cta"' in html  # full URLs untouched
    assert "<p>hi</p>" in html and "<svg" in html


def test_root_relative_without_origin():
    html = render(PAGE)
    assert '<a href="/resource/scta">Browse</a>' in html


def test_routes_send_prefixes_to_other_apps():
    html = render(PAGE, routes="/docs=http://localhost:8030,/community=http://localhost:8030", origin="http://localhost:8020")
    assert '<a href="http://localhost:8030/docs/">Docs</a>' in html
    assert '<a href="http://localhost:8030/community/members/">Members</a>' in html
    assert '<a href="http://localhost:8020/resource/scta">Browse</a>' in html


def test_resolve():
    routes = scta_theme.parse_routes("/docs=http://a, /=http://b/, /docs/api=http://c, junk")
    assert scta_theme.resolve("/docs/x", "", routes) == "http://a/docs/x"
    assert scta_theme.resolve("/docs/api/y", "", routes) == "http://c/docs/api/y"
    assert scta_theme.resolve("/docsy", "", routes) == "http://b/docsy"  # prefix is a path segment
    assert scta_theme.resolve("/#data", "", routes) == "http://b/#data"
    assert scta_theme.resolve("https://x.org/", "", routes) == "https://x.org/"
    assert scta_theme.resolve("#top", "http://o", []) == "#top"


def test_site_json_links_are_paths_or_urls():
    s = scta_theme.site()
    links = [i["href"] for i in s["nav"]] + [l["href"] for c in s["footer"] for l in c["links"]]
    assert all(re.match(r"(/|https?://)", h) for h in links)

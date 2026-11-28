"""Dữ liệu header, menu và footer cho mọi template."""

from django.urls import reverse

from . import content


def _links(items):
    return [{"label": label, "url": reverse(url_name), "name": url_name} for label, url_name in items]


def site(request):
    return {
        "site": {
            "menu_groups": [
                {"title": g["title"], "open": g.get("open", False), "links": _links(g["links"])}
                for g in content.MENU_GROUPS
            ],
            "footer_columns": [
                {"title": c["title"], "links": _links(c["links"])} for c in content.FOOTER_COLUMNS
            ],
            "social": content.SOCIAL_LINKS,
            "store": content.STORE,
            "countries": content.COUNTRIES,
            "languages": content.LANGUAGES,
        }
    }

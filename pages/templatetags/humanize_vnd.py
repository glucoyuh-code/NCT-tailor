"""Định dạng tiền Việt: 9000000 → "9.000.000 ₫"."""

from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def vnd(value):
    if value in (None, ""):
        return ""
    try:
        number = int(Decimal(str(value)))
    except (InvalidOperation, ValueError):
        return value
    return f"{number:,}".replace(",", ".") + " ₫"

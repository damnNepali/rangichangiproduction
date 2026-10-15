"""Template filters for Nepali dates.

{{ d|bs }}       २०८३ असोज २९, बिहीबार
{{ d|bs_short }} २०८३ असोज २९
{{ d|bs_en }}    29 Asoj 2083 B.S.
{{ d|ad }}       15 Oct 2026
"""
from django import template

from studio import bs as B

register = template.Library()


@register.filter
def bs(day):
    try:
        return B.fmt_np(day)
    except Exception:
        return ""


@register.filter
def bs_short(day):
    try:
        return B.fmt_np(day, weekday=False)
    except Exception:
        return ""


@register.filter
def bs_en(day):
    try:
        return B.fmt_en(day) + " B.S."
    except Exception:
        return ""


@register.filter
def ad(day):
    return day.strftime("%-d %b %Y") if day else ""


@register.filter
def np_num(n):
    return B.np_num(n)


@register.filter
def bs_day(day):
    try:
        return B.np_num(B.to_bs(day).day)
    except Exception:
        return ""


@register.filter
def bs_mon(day):
    try:
        return B.MONTHS_NP[B.to_bs(day).month - 1]
    except Exception:
        return ""


@register.filter
def bs_iso(day):
    try:
        b = B.to_bs(day)
        return f"{b.year}-{b.month}-{b.day}"
    except Exception:
        return ""

"""Bikram Sambat (Nepali) dates. Stored dates stay A.D. in the database; everything shown and typed is B.S."""
import datetime

import nepali_datetime as nd

MONTHS_NP = ["बैशाख", "जेठ", "असार", "साउन", "भदौ", "असोज", "कात्तिक", "मंसिर", "पुस", "माघ", "फागुन", "चैत"]
MONTHS_EN = ["Baisakh", "Jestha", "Asar", "Shrawan", "Bhadra", "Asoj", "Kartik", "Mangsir", "Poush", "Magh",
             "Falgun", "Chaitra"]
DAYS_NP = ["सोमबार", "मंगलबार", "बुधबार", "बिहीबार", "शुक्रबार", "शनिबार", "आइतबार"]  # Python weekday() order
DAYS_SHORT_NP = ["आइत", "सोम", "मंगल", "बुध", "बिही", "शुक्र", "शनि"]                       # calendar header, Sunday first
DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")
YEARS = range(2075, 2096)


def np_num(n):
    return str(n).translate(DIGITS)


def to_bs(day):
    if isinstance(day, datetime.datetime):
        day = day.date()
    return nd.date.from_datetime_date(day)


def to_ad(year, month, day):
    return nd.date(int(year), int(month), int(day)).to_datetime_date()


def today_bs():
    from django.utils import timezone
    return to_bs(timezone.localdate())


def month_first_ad(year, month):
    return to_ad(year, month, 1)


def days_in_month(year, month):
    nxt = (year + (month == 12), 1 if month == 12 else month + 1)
    return (month_first_ad(*nxt) - month_first_ad(year, month)).days


def fmt_np(day, weekday=True):
    """२०८३ असोज २९, बिहीबार"""
    if not day:
        return ""
    b = to_bs(day)
    text = f"{np_num(b.year)} {MONTHS_NP[b.month - 1]} {np_num(b.day)}"
    return text + (f", {DAYS_NP[day.weekday()]}" if weekday else "")


def fmt_en(day, weekday=False):
    """29 Asoj 2083 (for PDFs, which need Latin letters)"""
    if not day:
        return ""
    b = to_bs(day)
    text = f"{b.day} {MONTHS_EN[b.month - 1]} {b.year}"
    return (day.strftime("%A, ") + text) if weekday else text

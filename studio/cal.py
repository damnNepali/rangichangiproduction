"""Month calendars laid out by Nepali (B.S.) months, weeks starting on Sunday."""
import datetime

from . import bs as B

DAY_NAMES = B.DAYS_SHORT_NP


def shift(year, month, delta):
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def read_month(request, today):
    """B.S. year and month from ?y=&m=, defaulting to the current Nepali month."""
    now = B.to_bs(today)
    try:
        year, month = int(request.GET.get("y", now.year)), int(request.GET.get("m", now.month))
        if not (B.YEARS.start <= year < B.YEARS.stop and 1 <= month <= 12):
            raise ValueError
    except (TypeError, ValueError):
        year, month = now.year, now.month
    return year, month


def month_context(year, month, today, by_date):
    """by_date maps an A.D. date to whatever should be shown on that day."""
    first = B.month_first_ad(year, month)
    n_days = B.days_in_month(year, month)
    lead = (first.weekday() + 1) % 7                     # Sunday = 0
    cells = [None] * lead
    for i in range(n_days):
        d = first + datetime.timedelta(days=i)
        cells.append({"date": d, "bs_day": B.np_num(i + 1), "in_month": True, "past": d < today,
                      "today": d == today, "items": by_date.get(d, [])})
    while len(cells) % 7:
        cells.append(None)
    weeks = [[c or {"in_month": False} for c in cells[i:i + 7]] for i in range(0, len(cells), 7)]
    last = first + datetime.timedelta(days=n_days - 1)
    ad_span = (f"{first:%b} – {last:%b %Y}" if first.year == last.year else f"{first:%b %Y} – {last:%b %Y}")
    prev_y, prev_m = shift(year, month, -1)
    next_y, next_m = shift(year, month, 1)
    now = B.to_bs(today)
    return {
        "weeks": weeks, "day_names": DAY_NAMES, "year": year, "month": month,
        "month_name": f"{B.MONTHS_NP[month - 1]} {B.np_num(year)}", "month_en": f"{B.MONTHS_EN[month - 1]} {year}",
        "ad_span": ad_span, "first_ad": first, "last_ad": last,
        "prev": {"y": prev_y, "m": prev_m}, "next": {"y": next_y, "m": next_m},
        "is_current": (year, month) <= (now.year, now.month),
    }

"""What the website calendar shows for each date: "full", "limited", "reserved", "pending" or nothing (free).

A date marked by hand in Studio → Availability always wins. Otherwise confirmed bookings decide:
MAX_EVENTS_PER_DAY or more is full, fewer than that (but at least one) is limited.
"""
from collections import Counter

from django.conf import settings

from .models import Booking, DayStatus


def auto_states(start, end):
    counts = Counter(Booking.objects.filter(
        event_date__range=(start, end), status__in=["confirmed", "completed"],
    ).values_list("event_date", flat=True))
    cap = settings.MAX_EVENTS_PER_DAY
    return {d: ("full" if n >= cap else "limited") for d, n in counts.items()}


def manual_states(start, end):
    return dict(DayStatus.objects.filter(date__range=(start, end)).values_list("date", "status"))


def day_states(start, end):
    states = auto_states(start, end)
    for d, s in manual_states(start, end).items():
        if s == DayStatus.FREE:
            states.pop(d, None)
        else:
            states[d] = s
    return states

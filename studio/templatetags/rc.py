from django import template

register = template.Library()


@register.filter
def npr(value):
    """Rupees with Nepali digit grouping: 180000 -> Rs 1,80,000."""
    try:
        number = int(value or 0)
    except (TypeError, ValueError):
        return value
    digits = str(abs(number))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups + [tail])
    return ("-" if number < 0 else "") + "Rs " + digits

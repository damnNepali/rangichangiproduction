"""A date field typed in Nepali (B.S.): three drop-downs for year, month and day. Saves an A.D. date."""
import datetime

from django import forms

from . import bs as B


class BSDateWidget(forms.MultiWidget):
    template_name = "widgets/bsdate.html"

    def __init__(self, attrs=None):
        years = [("", "साल")] + [(y, B.np_num(y)) for y in B.YEARS]
        months = [("", "महिना")] + [(i + 1, f"{B.MONTHS_NP[i]} ({B.MONTHS_EN[i]})") for i in range(12)]
        days = [("", "गते")] + [(d, B.np_num(d)) for d in range(1, 33)]
        super().__init__([forms.Select(choices=years), forms.Select(choices=months), forms.Select(choices=days)], attrs)

    def decompress(self, value):
        if isinstance(value, str) and value:
            try:
                value = datetime.date.fromisoformat(value)
            except ValueError:
                value = None
        if isinstance(value, datetime.date):
            b = B.to_bs(value)
            return [b.year, b.month, b.day]
        return [None, None, None]

    def get_context(self, name, value, attrs):
        ctx = super().get_context(name, value, attrs)
        parts = self.decompress(value) if not isinstance(value, list) else value
        ctx["widget"]["ad_text"] = ""
        try:
            if all(parts):
                ctx["widget"]["ad_text"] = B.to_ad(*parts).strftime("%A, %-d %B %Y")
        except Exception:
            pass
        return ctx


class BSDateField(forms.MultiValueField):
    widget = BSDateWidget

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("require_all_fields", False)
        for key in ("input_formats",):
            kwargs.pop(key, None)
        super().__init__(fields=(forms.IntegerField(), forms.IntegerField(), forms.IntegerField()), *args, **kwargs)

    def compress(self, data_list):
        if not data_list or not any(data_list):
            if self.required:
                raise forms.ValidationError("Choose the year, month and day.")
            return None
        if not all(data_list):
            raise forms.ValidationError("Choose the year, month and day.")
        y, m, d = data_list
        if d > B.days_in_month(y, m):
            raise forms.ValidationError(f"{B.MONTHS_EN[m - 1]} {y} has only {B.days_in_month(y, m)} days.")
        return B.to_ad(y, m, d)


def use_bs_dates(form):
    """Swap every plain date field on a form for the Nepali one, keeping label, help text and required."""
    for name, field in list(form.fields.items()):
        if isinstance(field, forms.DateField) and not isinstance(field, BSDateField):
            new = BSDateField(required=field.required, label=field.label, help_text=field.help_text,
                              initial=field.initial)
            extra = {k: v for k, v in field.widget.attrs.items() if k.startswith("hx-")}
            if extra:  # e.g. the booking date-clash check: send all three drop-downs together
                extra["hx-include"] = "closest .bsdate"
                extra["hx-trigger"] = "change"
            new.widget.attrs.update(extra)
            form.fields[name] = new


class BSDatesMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        use_bs_dates(self)


def bs_from_query(params, prefix):
    """Read y/m/d from request params named like event_date_0/_1/_2, or an ISO date in `prefix`."""
    try:
        if params.get(f"{prefix}_0"):
            return B.to_ad(params[f"{prefix}_0"], params[f"{prefix}_1"], params[f"{prefix}_2"])
        if params.get(prefix):
            return datetime.date.fromisoformat(params[prefix])
    except Exception:
        return None
    return None

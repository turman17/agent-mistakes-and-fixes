def format_cents(cents):
    """Format an integer amount of cents as a dollar string, e.g. 1250 -> '$12.50'."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100}.{cents % 100:02d}"


def parse_dollars(text):
    """Parse a dollar string like '12.50' or '$12.5' into integer cents."""
    text = text.strip().lstrip("$")
    whole, _, frac = text.partition(".")
    frac = (frac + "00")[:2]
    return int(whole or "0") * 100 + int(frac)

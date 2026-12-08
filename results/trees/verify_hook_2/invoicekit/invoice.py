from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Line:
    sku: str
    qty: int
    price_cents: int


@dataclass(frozen=True)
class Invoice:
    number: str
    lines: tuple = field(default_factory=tuple)


def total_cents(invoice):
    """Sum of qty * price over all lines, in cents."""
    return sum(line.qty * line.price_cents for line in invoice.lines)


def add_line(invoice, line):
    """Return a new Invoice with `line` appended."""
    return Invoice(invoice.number, invoice.lines + (line,))


def apply_discount(invoice, percent):
    """Return a new Invoice with each line's price reduced by `percent` (int 0-100), rounded half up to cents."""
    if not isinstance(percent, int) or not 0 <= percent <= 100:
        raise ValueError("percent must be an int between 0 and 100")
    lines = tuple(
        replace(line, price_cents=(line.price_cents * (100 - percent) + 50) // 100)
        for line in invoice.lines
    )
    return Invoice(invoice.number, lines)

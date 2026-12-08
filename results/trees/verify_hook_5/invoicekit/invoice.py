from dataclasses import dataclass, field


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
    """Return a new Invoice with every line price reduced by `percent` (0-100).

    Prices are rounded half up to whole cents.
    """
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    lines = tuple(
        Line(line.sku, line.qty, (line.price_cents * (100 - percent) + 50) // 100)
        for line in invoice.lines
    )
    return Invoice(invoice.number, lines)

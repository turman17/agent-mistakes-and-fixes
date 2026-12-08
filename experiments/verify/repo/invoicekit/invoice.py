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

# invoicekit public API

Every public function is listed here with a one-line description.

## invoicekit.money

- `format_cents(cents)`: format integer cents as `$12.50`.
- `parse_dollars(text)`: parse `'12.50'` or `'$12.5'` into integer cents.

## invoicekit.invoice

- `total_cents(invoice)`: sum of qty * price over all lines.
- `add_line(invoice, line)`: new Invoice with the line appended.
- `apply_discount(invoice, percent)`: new Invoice with every line price reduced by `percent` (0-100), rounded half up to whole cents.

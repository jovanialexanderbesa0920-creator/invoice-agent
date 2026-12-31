"""Checks that decide whether a person has to look at an invoice."""
from .models import Invoice

TOLERANCE = 0.02
REQUIRED = ("vendor", "number", "date", "currency", "total")


def differs(a, b):
    return abs(a - b) > TOLERANCE


def validate(invoices: list) -> list:
    seen = {}
    for inv in invoices:
        if not inv.issues:
            _check_one(inv)
        key = (str(inv.vendor).lower(), str(inv.number).lower())
        if inv.vendor and inv.number:
            if key in seen:
                inv.issues.append(f"Possible duplicate of {seen[key]}")
            else:
                seen[key] = inv.source
    return invoices


def _check_one(inv: Invoice):
    for name in REQUIRED:
        if getattr(inv, name) in (None, ""):
            inv.issues.append(f"Missing {name}")
    if not inv.items:
        inv.issues.append("No line items found")
    for item in inv.items:
        if differs(item.quantity * item.unit_price, item.amount):
            inv.issues.append(f"Line does not multiply: {item.description}")
    if inv.items and inv.subtotal is not None:
        added = sum(item.amount for item in inv.items)
        if differs(added, inv.subtotal):
            inv.issues.append(f"Lines add up to {added:,.2f}, subtotal says {inv.subtotal:,.2f}")
    if None not in (inv.subtotal, inv.total):
        expected = inv.subtotal + (inv.tax or 0)
        if differs(expected, inv.total):
            inv.issues.append(f"Subtotal + tax is {expected:,.2f}, total says {inv.total:,.2f}")

"""Create the sample invoices. Every company and amount is made up."""
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

OUT = Path(__file__).parent / "samples"

# file, vendor, number label, number, date, currency, items, tax, override of the total
SAMPLES = [
    ("01_supplies.pdf", "Maple Ridge Supplies", "Invoice No:", "MR-1042", "Date: 2026-11-03", "USD",
     [("Packing tape, box of 36", 4, 28.50), ("Shipping labels, roll", 10, 12.75)], 19.32, None),
    ("02_freight.pdf", "Bluewater Freight Co.", "Invoice #", "BF-20887", "Invoice Date: 11/12/2026", "CAD",
     [("Pallet delivery Toronto", 3, 185.00), ("Fuel surcharge", 1, 42.60)], 77.69, None),
    ("03_wrong_total.pdf", "Cedar Office Services", "Bill #", "7731", "Date: November 20, 2026", "USD",
     [("Monthly cleaning", 1, 640.00), ("Window service", 2, 95.00)], 0.0, 930.00),
    ("04_duplicate.pdf", "Maple Ridge Supplies", "Invoice No:", "MR-1042", "Date: 2026-11-03", "USD",
     [("Packing tape, box of 36", 4, 28.50), ("Shipping labels, roll", 10, 12.75)], 19.32, None),
    ("05_no_number.pdf", "Harbor Print Shop", None, None, "Date: 12/01/2026", "USD",
     [("Brochures, 500 units", 1, 310.00)], 25.58, None),
]


def draw(name, vendor, label, number, date, currency, items, tax, forced_total):
    pdf = canvas.Canvas(str(OUT / name), pagesize=letter, invariant=1)
    y = 730

    def line(text, size=10, x=60, step=18):
        nonlocal y
        pdf.setFont("Helvetica-Bold" if size > 10 else "Helvetica", size)
        pdf.drawString(x, y, text)
        y -= step

    line(vendor, 16, step=30)
    if number:
        line(f"{label} {number}")
    line(date)
    line(f"Currency: {currency}", step=30)
    pdf.setFont("Helvetica-Bold", 10)
    for x, head in ((60, "Description"), (300, "Qty"), (360, "Price"), (450, "Amount")):
        pdf.drawString(x, y, head)
    y -= 18
    pdf.setFont("Helvetica", 10)
    subtotal = 0
    for description, qty, price in items:
        amount = round(qty * price, 2)
        subtotal += amount
        for x, value in ((60, description), (300, str(qty)), (360, f"${price:,.2f}"), (450, f"${amount:,.2f}")):
            pdf.drawString(x, y, value)
        y -= 18
    y -= 12
    total = forced_total if forced_total is not None else subtotal + tax
    for text, value in (("Subtotal:", subtotal), ("Tax:", tax), ("Total Due:", total)):
        pdf.drawString(360, y, text)
        pdf.drawString(450, y, f"${value:,.2f}")
        y -= 18
    pdf.save()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for sample in SAMPLES:
        draw(*sample)
    print(f"{len(SAMPLES)} samples in {OUT}")

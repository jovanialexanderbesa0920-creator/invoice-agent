"""Write the workbook: one row per invoice, plus the line items."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER = PatternFill("solid", fgColor="1F3A5F")
REVIEW = PatternFill("solid", fgColor="FDE9D9")


def safe(value):
    """Keep text from an invoice from being run as a spreadsheet formula."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@"):
        return "'" + value
    return value


def _sheet(ws, headers, rows, money, widths):
    ws.append(headers)
    for cell in ws[1]:
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), HEADER
    for row in rows:
        ws.append([safe(value) for value in row])
    for col in money:
        for cell in ws[get_column_letter(col)][1:]:
            cell.number_format = "#,##0.00"
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def export(invoices, path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"
    _sheet(
        ws,
        ["Status", "Vendor", "Invoice", "Date", "Currency", "Subtotal", "Tax", "Total", "What to check", "File"],
        [[i.status, i.vendor, i.number, i.date, i.currency, i.subtotal, i.tax, i.total,
          "; ".join(i.issues), i.source] for i in invoices],
        money=(6, 7, 8), widths=(10, 28, 14, 12, 10, 12, 10, 12, 58, 26),
    )
    for row in ws.iter_rows(min_row=2):
        if row[0].value == "REVIEW":
            for cell in row:
                cell.fill = REVIEW
    _sheet(
        wb.create_sheet("Line items"),
        ["Vendor", "Invoice", "Description", "Quantity", "Unit price", "Amount"],
        [[i.vendor, i.number, x.description, x.quantity, x.unit_price, x.amount]
         for i in invoices for x in i.items],
        money=(5, 6), widths=(28, 14, 38, 10, 12, 12),
    )
    wb.save(path)

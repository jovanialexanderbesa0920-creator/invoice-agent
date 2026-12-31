from pathlib import Path
from types import SimpleNamespace

import pytest
from openpyxl import load_workbook

import make_samples
from invoice_agent.__main__ import main
from invoice_agent.export import safe
from invoice_agent.extract import extract, extract_claude
from invoice_agent.models import Invoice, LineItem
from invoice_agent.validate import validate


@pytest.fixture(scope="session")
def samples(tmp_path_factory):
    make_samples.OUT = tmp_path_factory.mktemp("samples")
    for sample in make_samples.SAMPLES:
        make_samples.draw(*sample)
    return make_samples.OUT


def test_reads_every_field(samples):
    inv = extract(samples / "02_freight.pdf")
    assert (inv.vendor, inv.number, inv.date, inv.currency) == (
        "Bluewater Freight Co.", "BF-20887", "2026-11-12", "CAD")
    assert (inv.subtotal, inv.tax, inv.total) == (597.60, 77.69, 675.29)
    assert inv.items[0] == LineItem("Pallet delivery Toronto", 3, 185.00, 555.00)


def test_batch_flags_only_the_bad_ones(samples, tmp_path):
    out = tmp_path / "out.xlsx"
    main([str(samples), "-o", str(out)])
    rows = list(load_workbook(out)["Invoices"].iter_rows(min_row=2, values_only=True))
    assert [r[0] for r in rows] == ["OK", "OK", "REVIEW", "REVIEW", "REVIEW"]
    assert "total says 930.00" in rows[2][8]
    assert "duplicate" in rows[3][8]
    assert rows[4][8] == "Missing number"


def test_broken_file_does_not_stop_the_batch(samples, tmp_path):
    (tmp_path / "bad.pdf").write_text("not a pdf")
    (tmp_path / "good.pdf").write_bytes((samples / "01_supplies.pdf").read_bytes())
    out = tmp_path / "out.xlsx"
    main([str(tmp_path), "-o", str(out)])
    rows = list(load_workbook(out)["Invoices"].iter_rows(min_row=2, values_only=True))
    assert [r[0] for r in rows] == ["REVIEW", "OK"]


def test_wrong_line_is_flagged():
    inv = Invoice("x", "V", "1", "2026-01-01", "USD", 30, 0, 30, [LineItem("Pens", 2, 10, 30)])
    validate([inv])
    assert inv.issues == ["Line does not multiply: Pens"]


def test_claude_engine_maps_the_reply():
    data = dict(vendor="V", number="9", date="2026-01-02", currency="USD", subtotal=5, tax=0, total=5,
                items=[dict(description="Pen", quantity=1, unit_price=5, amount=5)])
    reply = SimpleNamespace(content=[SimpleNamespace(type="tool_use", input=data)])
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kwargs: reply))
    inv = extract_claude("text", "a.pdf", client)
    assert validate([inv])[0].status == "OK"


def test_formulas_are_neutralised():
    assert safe("=HYPERLINK(1)") == "'=HYPERLINK(1)"
    assert safe(-5) == -5

# Invoice agent

Reads PDF invoices, checks the math, and writes a clean Excel file. Anything that looks wrong is marked for a person to review instead of going through silently.

![Result](docs/result.png)

## What it catches

- Totals that do not match subtotal plus tax
- Line items that do not multiply or add up
- Duplicate invoices (same vendor and number)
- Missing vendor, number, date, currency or total
- Scanned or damaged files, without stopping the rest of the batch

## Try it

```bash
pip install -r requirements.txt
python make_samples.py
python -m invoice_agent samples -o invoices.xlsx
```

Output for the five sample invoices:

```
OK     01_supplies.pdf
OK     02_freight.pdf
REVIEW 03_wrong_total.pdf        Subtotal + tax is 830.00, total says 930.00
REVIEW 04_duplicate.pdf          Possible duplicate of 01_supplies.pdf
REVIEW 05_no_number.pdf          Missing number

5 invoices, 3 need review -> invoices.xlsx
```

The sample companies and amounts are made up.

## Two ways to read an invoice

| Engine | Best for | Needs |
|---|---|---|
| `rules` (default) | Layouts you already know | Nothing, runs offline |
| `claude` | Layouts that vary by vendor | `ANTHROPIC_API_KEY`; sends the invoice text to the Claude API |

```bash
python -m invoice_agent samples --engine claude
```

Both engines go through the same checks, so a misread number is caught by the math whenever the figures stop adding up.

## Limits

- It does not read scanned images; those are flagged for review.
- The `rules` engine only knows layouts like the samples.
- The checks catch figures that do not add up, not a wrong vendor name or date.

## Tests

```bash
python -m pytest
```

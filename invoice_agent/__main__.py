import argparse
import sys
from pathlib import Path

from .export import export
from .extract import extract
from .models import Invoice
from .validate import validate


def main(argv=None):
    parser = argparse.ArgumentParser(prog="invoice_agent", description="PDF invoices to a checked Excel file")
    parser.add_argument("folder", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("invoices.xlsx"))
    parser.add_argument("--engine", choices=("rules", "claude"), default="rules")
    args = parser.parse_args(argv)

    files = sorted(args.folder.glob("*.pdf"))
    if not files:
        sys.exit(f"No PDF files in {args.folder}")
    invoices = []
    for path in files:
        try:
            invoices.append(extract(path, args.engine))
        except Exception as error:  # one bad file must not stop the batch
            invoices.append(Invoice(source=path.name, issues=[f"Could not process: {error}"]))
    validate(invoices)
    export(invoices, args.output)
    for inv in invoices:
        print(f"{inv.status:7}{inv.source:26}{'; '.join(inv.issues)}")
    pending = sum(inv.status == "REVIEW" for inv in invoices)
    print(f"\n{len(invoices)} invoices, {pending} need review -> {args.output}")


if __name__ == "__main__":
    main()

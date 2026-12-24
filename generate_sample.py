"""Write SYNTHETIC receiving and NCR data for the supplier scorecard.

All rows are made up. Planted stories:
  * Supplier F has the worst raw NCR rate, but on only 3 receipts: the
    interval is wide and one bad week should not get them dropped.
  * Supplier B has many NCRs, but most are caused by our own design or
    handling. Its supplier-caused rate is ordinary.
  * Supplier D's supplier-caused problems are mostly found AFTER incoming
    inspection passed them (escapes): the inspection plan, not just the
    supplier, needs attention.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "data"
rng = random.Random(12)

# supplier: (receipts, P(receipt has a supplier-caused defect), P(extra non-supplier NCR per receipt),
#            P(supplier defect escapes incoming inspection), P(late))
SUPPLIERS = {
    "Supplier A": (40, 0.05, 0.05, 0.2, 0.10),
    "Supplier B": (35, 0.06, 0.35, 0.2, 0.05),
    "Supplier C": (30, 0.10, 0.05, 0.2, 0.30),
    "Supplier D": (28, 0.20, 0.05, 0.8, 0.08),
    "Supplier E": (25, 0.03, 0.04, 0.2, 0.04),
    "Supplier F": (3, 0.67, 0.00, 0.0, 0.00),
}
PARTS = {"Supplier A": "FC-210", "Supplier B": "MTR-410", "Supplier C": "RAD-230", "Supplier D": "CAM-310",
         "Supplier E": "BAT-500", "Supplier F": "ESC-430"}
OTHER_CAUSES = ["design", "handling", "workmanship"]


def main():
    OUT.mkdir(exist_ok=True)
    receipts, ncrs = [], []
    start = date(2026, 1, 5)
    for sup, (n, p_def, p_other, p_escape, p_late) in SUPPLIERS.items():
        for k in range(n):
            rid = f"R-{len(receipts) + 1:04d}"
            promised = start + timedelta(days=rng.randint(0, 330))
            late = rng.random() < p_late
            received = promised + timedelta(days=rng.randint(1, 12) if late else -rng.randint(0, 3))
            qty = rng.choice([10, 20, 25, 50])
            defect = rng.random() < p_def if sup != "Supplier F" else k < 2
            incoming = "pass"
            if defect:
                escaped = rng.random() < p_escape
                found = rng.choice(["production", "test"]) if escaped else "incoming"
                if not escaped:
                    incoming = "fail"
                ncrs.append((f"SN-{len(ncrs) + 1:04d}", rid, sup, PARTS[sup], found, "supplier"))
                if sup == "Supplier F":
                    ncrs.append((f"SN-{len(ncrs) + 1:04d}", rid, sup, PARTS[sup], "incoming", "supplier"))
            if rng.random() < p_other:
                ncrs.append((f"SN-{len(ncrs) + 1:04d}", rid, sup, PARTS[sup], rng.choice(["production", "test"]),
                             rng.choice(OTHER_CAUSES)))
            receipts.append((rid, sup, PARTS[sup], qty, promised.isoformat(), received.isoformat(), incoming))
    with open(OUT / "receipts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["receipt_id", "supplier", "part_number", "qty", "promised_date", "received_date", "incoming_inspection"])
        w.writerows(receipts)
    with open(OUT / "ncrs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ncr_id", "receipt_id", "supplier", "part_number", "found_at", "cause"])
        w.writerows(ncrs)
    print(f"Wrote {len(receipts)} receipts and {len(ncrs)} NCRs (synthetic) to {OUT}")


if __name__ == "__main__":
    main()

"""Build supplier_scorecard.html: a plain-language, clickable scorecard.

Reads data/receipts.csv and data/ncrs.csv (synthetic by default) and embeds them
in app_template.html. Standard library only.

    python build_app.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
PART_NAMES = {
    "FC-210": "flight controller",
    "MTR-410": "motor",
    "RAD-230": "radio",
    "CAM-310": "camera",
    "BAT-500": "battery",
    "ESC-430": "speed controller",
}


def load(data_dir):
    receipts = list(csv.DictReader(open(Path(data_dir) / "receipts.csv", newline="")))
    ncrs = list(csv.DictReader(open(Path(data_dir) / "ncrs.csv", newline="")))
    suppliers = {}
    for r in receipts:
        s = suppliers.setdefault(r["supplier"], {"name": r["supplier"], "deliveries": 0, "on_time": 0, "parts": []})
        s["deliveries"] += 1
        s["on_time"] += r["received_date"] <= r["promised_date"]
        if r["part_number"] not in s["parts"]:
            s["parts"].append(r["part_number"])
    reports = [
        {"id": n["ncr_id"], "delivery": n["receipt_id"], "supplier": n["supplier"],
         "part": n["part_number"], "found": n["found_at"], "cause": n["cause"]}
        for n in ncrs
    ]
    return {"suppliers": list(suppliers.values()), "reports": reports, "partNames": PART_NAMES}


def build(data_dir=HERE / "data", out=HERE / "supplier_scorecard.html"):
    data = load(data_dir)
    tpl = (HERE / "app_template.html").read_text()
    payload = json.dumps(data).replace("<", "\\u003c")
    Path(out).write_text(tpl.replace("/*DATA*/null", payload))
    return data


if __name__ == "__main__":
    d = build()
    print(f"{len(d['suppliers'])} suppliers, {len(d['reports'])} defect reports -> supplier_scorecard.html")

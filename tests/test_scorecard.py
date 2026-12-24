import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import build_scorecard  # noqa: E402
import generate_sample  # noqa: E402


def test_wilson_interval_is_wide_for_small_samples():
    lo_small, hi_small = build_scorecard.wilson(2, 3)
    lo_big, hi_big = build_scorecard.wilson(20, 30)
    assert lo_small < lo_big and hi_small > hi_big
    assert build_scorecard.wilson(0, 0) == (0.0, 1.0)


def test_planted_stories(tmp_path):
    generate_sample.main()
    rows, fleet = build_scorecard.build(HERE / "data", tmp_path / "s.html")
    calls = {r["supplier"]: r["call"] for r in rows}
    raw_rank = {r["supplier"]: r["raw_rank"] for r in rows}
    assert raw_rank["Supplier F"] == 1 and calls["Supplier F"].startswith("Watch")
    assert raw_rank["Supplier B"] <= 2 and calls["Supplier B"] == "OK"
    assert "inspection" in calls["Supplier D"]
    assert "Synthetic data" in (tmp_path / "s.html").read_text()

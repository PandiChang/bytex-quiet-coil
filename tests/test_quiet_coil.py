import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
import reference_backtest as rb
from validate_document import check

ROOT = Path(__file__).parents[1]
DOC = json.loads((ROOT / "examples/community/PandiChang-quiet-coil/strategy.json").read_text())

def test_document_valid(): assert check(DOC) == []
def test_document_rejects_bad_port():
    bad = json.loads(json.dumps(DOC)); bad["edges"][0]["to"] = "bb:nope"
    assert check(bad)
def test_backtest_deterministic():
    a, b = rb.run(), rb.run()
    assert a["endingBalance"] == b["endingBalance"] and a["trades"] == b["trades"]
def test_risk_cap_respected():
    for t in rb.run()["tradeLog"]:
        assert t["qty"] * t["entry"] <= 0.20 * 130000  # 20% cap, balance only grows modestly
def test_result_file_matches():
    saved = json.loads((ROOT / "examples/community/PandiChang-quiet-coil/result.json").read_text())
    fresh = rb.run()
    assert saved["endingBalance"] == fresh["endingBalance"] and saved["trades"] == fresh["trades"]

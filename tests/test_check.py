from decimal import Decimal
from pathlib import Path
from cube_csv.capacities import CAPACITIES, normalize_type
from cube_csv.check import audit, cbm_from_cm

EX = Path(__file__).resolve().parents[1] / "examples"


def test_capacities_and_cbm():
    assert CAPACITIES["20GP"] == Decimal("33.2")
    assert CAPACITIES["40GP"] == Decimal("67.7")
    assert CAPACITIES["40HC"] == Decimal("76.4")
    assert CAPACITIES["45HC"] == Decimal("86.0")
    assert normalize_type("40HQ") == "40HC"
    # 120x80x50 cm * 2 pieces = 0.96 CBM (same carton as the dim-csv / DHL example)
    assert cbm_from_cm(Decimal("120"), Decimal("80"), Decimal("50"), Decimal("2")) == Decimal("0.96")


def test_clean():
    findings, summary = audit(EX / "load-clean.csv")
    assert findings == []
    assert summary["containers"] == 1


def test_messy():
    findings, _ = audit(EX / "load.csv")
    codes = {f.code for f in findings}
    assert "over-capacity" in codes
    assert "tight-fit" in codes
    assert "unknown-type" in codes
    over = [f for f in findings if f.code == "over-capacity"][0]
    assert "33.2" in over.message

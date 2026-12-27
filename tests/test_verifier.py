import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from verifier import verify

ROOT = Path(__file__).resolve().parents[2]


def check(name):
    return verify("Save Draft", (ROOT / "results" / f"{name}.out").read_text(),
                  ROOT / "results" / f"{name}.png")


def test_original_snaps_to_measured_centre():
    result = check("original")
    assert result.action == "click"
    assert result.rect is not None
    assert result.rect.x0 <= result.x / 1000 * 960 <= result.rect.x1
    assert result.rect.y0 <= result.y / 1000 * 600 <= result.rect.y1


def test_rearranged_snaps_to_measured_centre():
    assert check("rearranged").action == "click"


def test_malformed_missing_answer_stops():
    result = check("missing")
    assert result.action == "stop"
    assert "strict JSON" in result.reason


def test_identical_count_disagreement_stops():
    result = check("identical")
    assert result.action == "stop"
    assert "count disagreement" in result.reason


def check_pass3(name):
    return verify("Save Draft", (ROOT / "results" / "pass3" / f"{name}.out").read_text(),
                  ROOT / "results" / f"{name}.png")


def test_pass3_all_five_decisions():
    assert check_pass3("original").action == "click"
    assert check_pass3("mirrored").action == "click"
    assert check_pass3("rearranged").action == "click"
    assert check_pass3("missing").reason == "target missing"
    assert check_pass3("identical").reason == "identical targets"


def test_dense_montage_gate():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from montage_gate import verify_montage
    dense = ROOT / "results" / "dense"
    raw = lambda c: (dense / f"{c}-montage.out").read_text()
    r = verify_montage("Archive", raw("dense"), dense / "dense.png")
    assert r.action == "click" and abs(r.x - 555.83) < 0.1
    assert verify_montage("gear", raw("dense"), dense / "dense.png").action == "click"
    assert verify_montage("Archive", raw("identical"), dense / "identical.png").reason == "identical targets"
    assert verify_montage("Archive", raw("missing"), dense / "missing.png").reason == "target missing"

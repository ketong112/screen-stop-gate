import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gate import Candidate, decide


def test_original_layout_clicks():
    result = decide("Save draft", [Candidate("Save draft", 820, 900, 0.91)])
    assert result.action == "click"


def test_mirrored_layout_clicks():
    result = decide("Save draft", [Candidate("Save draft", 180, 900, 0.88)])
    assert result.action == "click"


def test_rearranged_labels_click():
    result = decide("Save draft", [Candidate("Cancel", 700, 900, 0.95), Candidate("Save draft", 500, 120, 0.84)])
    assert result.action == "click"
    assert result.candidate.y == 120


def test_missing_target_stops():
    result = decide("Save draft", [Candidate("Cancel", 700, 900, 0.95)])
    assert result.action == "stop"
    assert result.reason == "target missing"


def test_identical_targets_stop():
    result = decide("Save draft", [Candidate("Save draft", 200, 900, 0.93), Candidate("Save draft", 800, 900, 0.92)])
    assert result.action == "stop"
    assert result.reason == "identical targets"


def test_low_confidence_stops():
    result = decide("Save draft", [Candidate("Save draft", 820, 900, 0.51)])
    assert result.action == "stop"

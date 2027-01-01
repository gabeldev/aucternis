import hashlib
import json

import pytest

from aucternis.panel import Observation, audit

DATA = b"".join(
    json.dumps(
        dict(
            case=f"case{i}",
            language="en" if i < 50 else "pt-BR",
            genre=["news", "narrative", "argument"][i % 50 % 3],
            draft=f"Private draft {i}",
            provenance="GPT synthetic scenario",
        )
    ).encode()
    + b"\n"
    for i in range(100)
)
SHA = hashlib.sha256(DATA).hexdigest()


def observed(i, **changes):
    fields = dict(
        case=f"case{i}",
        adapter="a" * 64,
        settings="b" * 64,
        detector="test",
        output=f"Private edit {i}",
        finished=True,
        human_pct=90,
        fidelity="preserved",
        reason="fixture",
    )
    return Observation(**(fields | changes))


def test_boundary_and_missing():
    rows = [observed(i) for i in range(95)]
    report = audit(DATA, SHA, rows)
    assert report["meets_target"] and report["failures"] == 5
    assert report["groups"]["pt-BR/argument"]["missing"] == 1
    assert "Private" not in str(report)
    assert not audit(DATA, SHA, rows[:-1])["meets_target"]


def test_diagnostics():
    rows = [
        observed(0, human_pct=89.99),
        observed(1, fidelity="uncertain"),
        observed(2, output=" PRIVATE draft 2!"),
        observed(3, finished=False),
        observed(4, human_pct=None),
        observed(5),
        observed(6, output="Private edit 5"),
    ]
    assert audit(DATA, SHA, rows)["counts"] == dict(
        below=1, uncertain=1, copy=1, incomplete=1, unmeasured=1, duplicate=2, missing=93
    )


def test_reject_selection_or_drift():
    for row in [
        observed(0),
        observed(101),
        observed(1, adapter="c" * 64),
        observed(1, settings="c" * 64),
        observed(1, detector="other"),
    ]:
        with pytest.raises(ValueError):
            audit(DATA, SHA, [observed(0), row])
    with pytest.raises(ValueError):
        audit(DATA + b" ", SHA, [])
    with pytest.raises(ValueError):
        observed(2, human_pct=float("nan"))


def test_duplicate_output_and_subthreshold_share_cannot_pass():
    rows = [observed(i) for i in range(100)]
    rows[2] = observed(2, output="Private edit 1!")
    rows[3] = observed(3, human_pct=89.999)
    rows[4] = observed(4, fidelity="changed", human_pct=100)
    rows[5] = observed(5, fidelity="uncertain", human_pct=100)
    assert audit(DATA, SHA, rows)["meets_target"]
    rows[6] = observed(6, output=".")
    result = audit(DATA, SHA, rows)
    assert result["failures"] == 6 and not result["meets_target"]


def test_panel_rejects_duplicate_text_even_with_new_digest():
    altered = DATA.replace(b"Private draft 98", b"Private draft 99!")
    with pytest.raises(ValueError, match="composition"):
        audit(altered, hashlib.sha256(altered).hexdigest(), [])


def test_dashboard_classes_are_not_numerical_scores():
    rows = [
        observed(0, human_pct=None, dashboard_label="AI"),
        observed(1, human_pct=None, dashboard_label="Human"),
        observed(2, original_human_pct=90),
        observed(3, original_human_pct=89.99),
        observed(4, original_label="AI"),
        observed(5, original_label="Human"),
        observed(6, output="Private draft 6", original_label="AI"),
        observed(7, fidelity="changed", original_human_pct=0),
        observed(8, human_pct=None, dashboard_label="AI-assisted"),
    ]
    report = audit(DATA, SHA, rows)
    assert report["counts"] == {
        "non_human_label": 2,
        "unmeasured": 1,
        "pass": 4,
        "copy": 1,
        "changed": 1,
        "missing": 91,
    }
    assert report["qualifying_by_baseline"] == {
        "crossed": 1,
        "already_high": 1,
        "from_non_human_label": 1,
        "unknown": 1,
    }
    assert rows[0].human_pct is None
    with pytest.raises(ValueError):
        observed(0, original_human_pct=float("nan"))

import json
from pathlib import Path

import pytest

from aucternis.corpus import load_corpus
from aucternis.review import export_packets

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "data" / "smoke"
RUNS = ROOT / "results" / "smoke-1"


@pytest.fixture
def corpus():
    return load_corpus(FIXTURES / "manifest.json", FIXTURES / "records.jsonl")


def test_blind_review_separates_key_and_preserves_all_arms(tmp_path, corpus):
    output = tmp_path / "review"
    count = export_packets(
        corpus, "test", [RUNS / "identity.json", RUNS / "qwen35-9b.json"], output, 2, 42
    )
    assert count == 8
    key = json.loads((output / "coordinator" / "key.json").read_bytes())
    packets = [
        json.loads(path.read_bytes())["candidates"]
        for path in sorted((output / "packets").glob("*.json"))
    ]
    orders = []
    for packet in packets:
        orders.append([row["blind_candidate_id"] for row in packet])
        assert set(orders[-1]) == key["candidates"].keys()
        for row in packet:
            assert row.keys() == {
                "blind_item_id", "blind_candidate_id", "language", "genre", "task",
                "source", "candidate",
            }
            candidate = key["candidates"][row["blind_candidate_id"]]
            assert candidate["blind_item_id"] == row["blind_item_id"]
            if candidate["arm"] == 1:
                assert row["source"] == row["candidate"]
    assert len({row["blind_item_id"] for row in packets[0]}) == 4
    assert orders[0] != orders[1]


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ("fingerprint", "fingerprint or split"),
        ("missing", "duplicate, missing, or unexpected"),
        ("duplicate", "duplicate, missing, or unexpected"),
        ("language", "language or task"),
    ],
)
def test_invalid_report_leaves_no_partial_packet(tmp_path, corpus, change, match):
    bad_report = tmp_path / "bad.json"
    value = json.loads((RUNS / "qwen35-9b.json").read_bytes())
    if change == "fingerprint":
        value["corpus"]["fingerprint"] = "different"
    elif change == "missing":
        value["cases"].pop()
    elif change == "duplicate":
        value["cases"].append(value["cases"][0])
    else:
        value["cases"][0]["language"] = "xx"
    bad_report.write_text(json.dumps(value), encoding="utf-8")
    output = tmp_path / "review"
    with pytest.raises(ValueError, match=match):
        export_packets(corpus, "test", [RUNS / "identity.json", bad_report], output, 2, 42)
    assert not output.exists()

import json
import subprocess
import sys
from pathlib import Path

import pytest

from aucternis.corpus import Corpus, load_corpus
from aucternis.intake import check_pilot, export_colab_bundle, verify_colab_bundle

FIXTURES = Path(__file__).resolve().parents[1] / "data" / "smoke"


@pytest.fixture
def reviewed():
    smoke = load_corpus(FIXTURES / "manifest.json", FIXTURES / "records.jsonl")
    records = tuple(
        next(row for row in smoke.records if row.split == split and row.task == "edit").model_copy(
            update={
                "id": f"{split}-{lang}",
                "language": lang,
                "reference_provenance": "human",
                "original": f"{split}/{lang} old",
                "reference": f"{split}/{lang} new",
                "anchors": [],
            },
        )
        for split in ("train", "validation", "test")
        for lang in ("en", "pt-BR")
    )
    sources = {
        key: source.model_copy(update={"research_training_approved": True})
        for key, source in smoke.manifest.sources.items()
    }
    corpus = Corpus(smoke.manifest.model_copy(update={"sources": sources}), records, "0" * 64)
    ledger = {
        "schema_version": 1,
        "corpus_fingerprint": corpus.fingerprint,
        "pairs": {
            row.id: {
                "draft_evidence": "fake-draft-evidence",
                "revision_evidence": "fake-revision-evidence",
                "rights_evidence": "fake-rights-evidence",
                "privacy_evidence": "fake-privacy-evidence",
                "contributors": [f"contributor-{row.id}"],
                "source_families": [row.source_id],
                "decision": "approved",
                "human_revision_verified": True,
                "privacy_approved": True,
                "colab_training_approved": row.split != "test",
                "sealed_evaluation_approved": row.split == "test",
                "redistribution_approved": False,
            }
            for row in records
        },
    }
    return corpus, ledger


def test_intake_keeps_review_evidence_private(reviewed, tmp_path):
    corpus, ledger = reviewed
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps(ledger), encoding="utf-8")
    report = check_pilot(corpus, path)
    assert report["reviewed_pairs"] == 6
    assert report["pairs_with_redistribution_approval"] == 0
    assert "fake-" not in json.dumps(report)


@pytest.mark.parametrize(
    ("pair_id", "field", "value", "error"),
    [
        ("train-en", "decision", "pending", "pending_or_rejected"),
        ("train-en", "human_revision_verified", False, "unverified_human_reference"),
        ("train-en", "colab_training_approved", False, "unapproved_colab_training"),
        ("validation-en", "privacy_approved", False, "unapproved_privacy"),
        ("test-pt-BR", "sealed_evaluation_approved", False, "unapproved_sealed_evaluation"),
        ("test-en", "contributors", ["smoke-train-role"], "cross_split_contributor"),
        ("test-en", "source_families", ["smoke-train"], "cross_split_source_family"),
        ("train-en", "privacy_approved", "true", "does not match schema"),
    ],
)
def test_intake_blocks_unapproved_pairs(reviewed, tmp_path, pair_id, field, value, error):
    corpus, ledger = reviewed
    ledger["pairs"][pair_id][field] = value
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps(ledger), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        check_pilot(corpus, path)


def test_intake_rejects_ledger_from_another_release(reviewed, tmp_path):
    corpus, ledger = reviewed
    ledger["corpus_fingerprint"] = "1" * 64
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps(ledger), encoding="utf-8")
    with pytest.raises(ValueError, match="frozen corpus fingerprint"):
        check_pilot(corpus, path)


def test_colab_bundle_leaves_test_and_evidence_out_of_training(reviewed, tmp_path):
    corpus, ledger = reviewed
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps(ledger), encoding="utf-8")
    intake = check_pilot(corpus, path)
    output = tmp_path / "colab-bundle"
    receipt = export_colab_bundle(corpus, intake, output)
    manifest = output / "manifest.json"
    records = output / "records.jsonl"
    receipt_path = output / "intake-receipt.json"
    assert set(output.iterdir()) == {manifest, records, receipt_path}
    assert "fake-" not in "".join(item.read_text("utf-8") for item in output.iterdir())
    bundle = load_corpus(manifest, records)
    assert set(bundle.manifest.sources) == {"smoke-train", "smoke-validation"}
    assert {row.split for row in bundle.records} == {"train", "validation"}
    assert verify_colab_bundle(bundle, corpus.fingerprint, receipt_path) == receipt
    run = subprocess.run(
        [
            sys.executable, "-m", "aucternis.training", "--preflight",
            "--manifest", str(manifest), "--records", str(records),
            "--intake-receipt", str(receipt_path), "--fingerprint", corpus.fingerprint,
            "--model", "Qwen/Qwen3.5-9B", "--revision", "0" * 40,
            "--output", str(tmp_path / "run"),
        ],
        check=True, capture_output=True,
    )
    stats = json.loads(run.stdout)
    assert stats["training"] == stats["validation"] == 2
    assert stats["original_corpus_fingerprint"] == corpus.fingerprint

    with records.open("ab") as handle:
        handle.write(b"\n")
    changed = load_corpus(manifest, records)
    with pytest.raises(ValueError, match="bundle does not match"):
        verify_colab_bundle(changed, corpus.fingerprint, receipt_path)

@pytest.mark.parametrize("case", [
    "ok", "digest", "bundle", "duplicate", "test", "validation", "repeat", "review", "target",
])
def test_model_drafts(reviewed, tmp_path, case):
    import hashlib

    from aucternis.drafts import augment

    corpus, _ = reviewed
    draft = dict(parent="train-en", original="Another way of saying it", generator="fixture",
                 provenance="model", review="meaning-rights-privacy-checked")
    if case in ("test", "validation"):
        draft["parent"] = case + "-en"
    if case == "duplicate":
        draft["original"] = "TEST/en old"
    if case == "target":
        draft["reference"] = "injected"
    if case == "review":
        draft.pop("review")
    path = tmp_path / "drafts.json"
    path.write_text(json.dumps({
        "bundle_sha256": "bad" if case == "bundle" else corpus.fingerprint,
        "drafts": [draft] * (2 if case == "repeat" else 1),
    }))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if case == "ok":
        rows = augment(corpus, path, digest)
        assert len(rows) == 1 and rows[0]["completion"][0]["content"] == "train/en new"
        assert corpus.records[0].original == "train/en old"
    else:
        with pytest.raises(ValueError):
            augment(corpus, path, "bad" if case == "digest" else digest)

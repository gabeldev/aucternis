import json
import subprocess
import sys
from pathlib import Path

import pytest

from aucternis.benchmark import evaluate
from aucternis.corpus import audit, load_corpus
from aucternis.editing import Edit, LocalEditor
from aucternis.training import last_complete_checkpoint, training_rows

DATA = Path(__file__).resolve().parents[1] / "data" / "smoke"


@pytest.fixture
def corpus():
    return load_corpus(DATA / "manifest.json", DATA / "records.jsonl")


def test_smoke_baseline(corpus):
    report = evaluate(corpus, "test", Edit, {"editor": "identity"})
    assert report["overall"]["cases"] == 4
    assert report["overall"]["exact_reference"] == 2
    assert report["overall"]["unnecessary_changes"] == 0
    assert report["overall"]["missing_anchors"] == 0
    assert report["overall"]["end_to_end_completion_tokens_per_second"] is None
    assert set(report["by_language"]) == {"pt-BR", "en"}


@pytest.mark.parametrize("field", ["author_id", "document_id", "source_id"])
def test_shared_groups_fail_across_splits(corpus, field):
    left, right = corpus.records[0], corpus.records[-1]
    modified = right.model_copy(update={field: getattr(left, field)})
    with pytest.raises(ValueError, match=f"{field} crosses splits"):
        audit([left, modified], corpus.manifest)


def test_near_duplicates_in_cross_split_revisions(corpus):
    left, right = corpus.records[0], corpus.records[-1]
    sentence = "um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze"
    first = left.model_copy(update={"reference": f"{sentence} quinze"})
    second = right.model_copy(update={"original": f"{sentence} dezesseis"})
    with pytest.raises(ValueError, match="near duplicate"):
        audit([first, second], corpus.manifest)


def test_constructed_pairs_do_not_enter_training(corpus):
    with pytest.raises(ValueError, match="approved human targets"):
        training_rows(corpus)


def test_training_rows_exclude_test(corpus):
    sources = {
        key: source.model_copy(update={"research_training_approved": True})
        for key, source in corpus.manifest.sources.items()
    }
    reviewed = tuple(
        item.model_copy(update={"reference_provenance": "human"})
        if item.split != "test" else item
        for item in corpus.records
    )
    corpus = type(corpus)(corpus.manifest.model_copy(update={"sources": sources}), reviewed, "test")
    train, validation = training_rows(corpus)
    assert len(train) == len(validation) == 2
    assert train[0]["completion"][0]["content"] == reviewed[0].reference


def test_cli_writes_report_and_refuses_overwrite(tmp_path):
    output = tmp_path / "report.json"
    command = [
        sys.executable, "-m", "aucternis.cli", "bench",
        "--manifest", str(DATA / "manifest.json"),
        "--records", str(DATA / "records.jsonl"),
        "--output", str(output),
    ]
    subprocess.run(command, check=True, capture_output=True)
    assert json.loads(output.read_text("utf-8"))["run"] == {"editor": "identity"}
    assert subprocess.run(command, check=False, capture_output=True).returncode == 1


def test_external_inference_endpoint_rejected():
    with pytest.raises(ValueError, match="loopback"):
        LocalEditor("https://example.org", "model", 128, 42, 10)


def test_resume_ignores_incomplete_checkpoint(tmp_path):
    for step in (4, 12, 16):
        (tmp_path / f"checkpoint-{step}").mkdir()
    assert last_complete_checkpoint(tmp_path) is None
    (tmp_path / "checkpoint-4" / ".saved").touch()
    (tmp_path / "checkpoint-12" / ".saved").touch()
    assert last_complete_checkpoint(tmp_path) == tmp_path / "checkpoint-12"

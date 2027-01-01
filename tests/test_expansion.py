import pytest

from aucternis.training import expansion_metadata


def bundle(key):
    return {"corpus_fingerprint": key, "intake_receipt": {"colab_corpus_fingerprint": key}}


def test_expansion():
    old, new = "a" * 64, "b" * 64
    assert expansion_metadata(bundle(old), bundle(new), old)["parent_corpus"] == old
    for a, b in [(bundle(new), bundle(old)), (bundle(old), bundle(old)),
                 (bundle(old), {"corpus_fingerprint": new}),
                 (bundle(old), dict(bundle(new), corpus_fingerprint=old))]:
        with pytest.raises(ValueError):
            expansion_metadata(a, b, old)

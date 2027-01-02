import hashlib
import json
import sys

import pytest

from aucternis.cli import main
from aucternis.evaluation import (
    CHECKS,
    DETECTORS,
    PUBLISHED,
    QUALITY,
    SCALES,
    Item,
    Result,
    against,
    base_score,
    beside_published,
    bypass,
    collect,
    compare,
    final_score,
    freeze,
    grade,
    holm,
    load_items,
    mcnemar,
    open_sealed,
    packets,
    quality,
    quoted,
    reject_official,
    seal,
    sign_flip,
    summary,
)

ITEMS = [Item(f"{lang}{n}", lang, f"Source {lang} {n}", f"g{n}")
         for lang in ("en", "pt-BR") for n in range(6)]
GOOD = {**dict.fromkeys(SCALES, 4), **dict.fromkeys(CHECKS, True)}


def result(name, value, human=True):
    grades = {i.id: dict.fromkeys(QUALITY, value) for i in ITEMS}
    return Result(name, grades, {d: {i.id: human for i in ITEMS} for d in DETECTORS})


def test_weights_are_complete():
    assert sum(QUALITY.values()) == sum(DETECTORS.values()) == 100
    assert len(QUALITY) == 8


def test_formula_reproduces_a_published_entry():
    # Aggregates of Phrasly Ultra in the release of 2026-12-29.
    metrics = {"readability": 73.2, "meaning": 75.6, "structure": 93.2, "factual_consistency": 90,
               "completeness": 72.8, "grammar_syntax": 70, "hallucination_free": 0,
               "stance_preservation": 65.2}
    rates = {"pangram": 98, "gptzero": 100, "originality": 100, "copyleaks": 100, "winston": 96,
             "zerogpt": 94, "wasitaigenerated": 72}
    published = PUBLISHED["Phrasly Ultra"]
    assert quality(metrics) == pytest.approx(published["quality"])
    assert bypass(rates) == pytest.approx(published["bypass"])
    base = base_score(bypass(rates), quality(metrics))
    assert base == pytest.approx(published["base"])
    assert final_score(base, 0.6833333) == pytest.approx(published["final"], abs=0.001)
    assert final_score(99, 1) == 100


def test_three_judges_are_joined_by_median_and_majority():
    low = {**dict.fromkeys(SCALES, 1), **dict.fromkeys(CHECKS, False)}
    joined = grade([GOOD, low, {**GOOD, "readability": 5}])
    assert joined["readability"] == joined["meaning"] == 80
    assert joined["hallucination_free"] == 100
    assert grade([GOOD, low, low])["factual_consistency"] == 0
    with pytest.raises(ValueError, match="3 judges"):
        grade([GOOD, GOOD])


def test_a_missing_detector_gives_no_weighted_score():
    assert bypass({"pangram": 100}) is None
    full = result("a", 80.0)
    partial = Result("a", full.grades, {"pangram": full.verdicts["pangram"]})
    made = summary(partial, ITEMS)["languages"]
    assert made["en"]["base"] is None and made["en"]["detectors"]["pangram"]["human"] == 6
    made = summary(full, ITEMS)["languages"]
    assert made["en"]["base"] == pytest.approx(94)
    assert made["pt-BR"]["base"] is None  # the official panel covers English only
    full.verdicts["gptzero"]["en0"] = None
    assert summary(full, ITEMS)["languages"]["en"]["base"] is None


def test_judging_is_blind_and_complete():
    outputs = {s: {i.id: f"{i.source} rewritten" for i in ITEMS} for s in ("open", "ultra")}
    prompts, key = packets(ITEMS, outputs, seed=3, size=5)
    assert len(prompts) == 5 and len(key) == 24
    assert not any(name in p for p in prompts for name in ("open", "ultra", "en0"))
    answers = [{"id": code, **GOOD, "evidence": ""} for code in key]
    made = collect(answers, key)
    assert set(made) == {"open", "ultra"} and len(made["open"]) == 12
    with pytest.raises(ValueError, match="not graded"):
        collect(answers[1:], key)
    with pytest.raises(ValueError, match="twice"):
        collect([*answers, answers[0]], key)
    for wrong in ({"extra": 1}, {"evidence": None}):
        with pytest.raises(ValueError, match="format"):
            collect([{**answers[0], **wrong}, *answers[1:]], key)
    with pytest.raises(ValueError, match="without evidence"):
        collect([{**answers[0], "grammar_syntax": False}, *answers[1:]], key)
    for wrong in ({"meaning": 6}, {"meaning": True}, {"grammar_syntax": 1}):
        with pytest.raises(ValueError, match="is not"):
            collect([{**answers[0], **wrong}, *answers[1:]], key)
    with pytest.raises(ValueError, match="every item"):
        packets(ITEMS, {"open": {"en0": "x"}}, seed=1)
    with pytest.raises(ValueError, match="not text"):
        packets(ITEMS[:1], {"open": {"en0": {"model": "open", "text": "x"}}}, seed=1)
    swapped = {"open": outputs["ultra"], "ultra": {**outputs["open"], "en0": "Another"}}
    assert set(packets(ITEMS, swapped, seed=3)[1]).isdisjoint(key)


def test_evidence_is_looked_up_in_the_rewrite():
    assert not quoted("...", "x") and quoted("", "x")
    assert quoted("a “blue”  Door.", 'It is a "blue" door')
    assert quoted("the cat | sat", "The cat then sat.") and not quoted("dog", "The cat sat.")


def test_verdicts_are_true_false_or_missing():
    with pytest.raises(ValueError, match="true, false or null"):
        Result("a", {}, {"pangram": {"en0": 2}})
    with pytest.raises(ValueError, match="unknown detector"):
        Result("a", {}, {"other": {}})


def test_the_final_set_opens_once_with_the_sealed_configurations(tmp_path):
    model = tmp_path / "model.gguf"
    model.write_bytes(b"one")
    a, b = freeze("open", {"samples": 4}, [model]), freeze("ultra", {"samples": 10}, [model])
    path = tmp_path / "seal.json"
    seal(path, ITEMS, [a, b], "Fewer factual failures, exact McNemar below .05")
    with pytest.raises(FileExistsError):
        seal(path, ITEMS, [a, b], "another rule")
    files = {"open": [model], "ultra": [model]}
    for configs in ([a, freeze("ultra", {"samples": 12}, [model])], [a, b, a]):
        with pytest.raises(ValueError, match="not the sealed ones"):
            open_sealed(path, ITEMS, configs, files)
    with pytest.raises(ValueError, match="edited"):
        open_sealed(path, ITEMS, [a, {**b, "settings": {"samples": 12}}], files)
    with pytest.raises(ValueError, match="texts"):
        open_sealed(path, ITEMS[1:], [a, b], files)
    with pytest.raises(ValueError, match="give the files"):
        open_sealed(path, ITEMS, [a, b])
    model.write_bytes(b"two")
    with pytest.raises(ValueError, match="not the frozen file"):
        open_sealed(path, ITEMS, [a, b], files)
    model.write_bytes(b"one")
    sealed = path.read_text("utf-8")
    path.write_text(sealed.replace("Fewer", "More"), "utf-8")
    with pytest.raises(ValueError, match="seal was edited"):
        open_sealed(path, ITEMS, [a, b], files)
    path.write_text(sealed, "utf-8")
    assert open_sealed(path, ITEMS, [a, b], files)["opened"]
    path.write_text(sealed, "utf-8")  # putting the seal back does not open it again
    with pytest.raises(ValueError, match="already opened"):
        open_sealed(path, ITEMS, [a, b], files)
    model.write_bytes(b"two")
    assert freeze("open", {"samples": 4}, [model])["fingerprint"] != a["fingerprint"]


def test_official_texts_are_refused(tmp_path):
    known = [hashlib.sha256(b"An official passage.").hexdigest()]
    with pytest.raises(ValueError, match="official"):
        reject_official(["fine", " An official passage.\n"], known)
    path = tmp_path / "items.json"
    path.write_text('[{"id":"a","language":"en","source":"An official passage."}]', "utf-8")
    assert load_items(path)[0].group == "a"
    with pytest.raises(ValueError, match="official"):
        load_items(path, known)


def test_comparison_reports_support_and_not_a_winner():
    same = compare(result("a", 80.0), result("b", 80.0), ITEMS)
    assert not same["quality"]["supported"] and same["checks"]["grammar_syntax"]["p"] == 1
    better = compare(result("a", 80.0), result("b", 0.0, human=False), ITEMS)
    assert better["quality"]["supported"] and better["quality"]["low"] == 80
    assert better["checks"]["factual_consistency"]["only_a"] == 12
    apart = [Item(i.id, i.language, i.source, i.id) for i in ITEMS]
    assert compare(result("a", 80.0), result("b", 0.0, human=False), apart)[
        "detectors"]["pangram"]["supported"]
    assert "winner" not in str(better)
    assert better["texts"] == 12 and better["groups"] == 6
    # Two languages of one text are one observation, so 12 agreeing texts are 6 signs.
    assert better["checks"]["factual_consistency"]["p"] == 2 / 2**6
    alone = compare(result("a", 80.0), result("b", 0.0), ITEMS[:1])
    assert alone["quality"]["p"] == 1 and not alone["quality"]["supported"]
    assert mcnemar(5, 0) == 0.0625
    assert sign_flip([1, 1, 1, -1, 1, 0]) == pytest.approx(mcnemar(4, 1))
    assert holm({"x": 0.01, "y": 0.04, "z": 0.03}) == pytest.approx(
        {"x": 0.03, "z": 0.06, "y": 0.06})


def test_published_scores_come_with_a_warning():
    assert beside_published(None)["differences"] is None
    made = beside_published(92.0)
    assert made["differences"]["Phrasly Ultra"] == 0.74 and "not evidence" in made["note"]


def test_targets_are_shown_beside_each_language_and_change_no_score():
    made = summary(result("a", 80.0), ITEMS)
    goals = against(made, {"meaning": 98, "quality": 80})
    assert set(goals) == {"en", "pt-BR"}
    assert goals["en"]["meaning"] == {"measured": 80, "target": 98, "gap": -18, "reached": False}
    assert goals["pt-BR"]["quality"]["reached"]
    for wrong in ({}, {"charm": 90}, {"meaning": 101}, {"meaning": True}):
        with pytest.raises(ValueError, match="target"):
            against(made, wrong)


def test_command_line_goes_from_outputs_to_a_report(tmp_path, monkeypatch, capsys):
    def run(*words):
        monkeypatch.setattr(sys, "argv", ["aucternis", "eval", *map(str, words)])
        return main()

    def save(name, value):
        (tmp_path / name).write_text(json.dumps(value), encoding="utf-8")
        return tmp_path / name

    items = save("items.json", [vars(i) for i in ITEMS])
    for name in ("open", "ultra"):
        save(f"{name}.json", {i.id: f"{i.source} by someone" for i in ITEMS})
    folder, report = tmp_path / "run", tmp_path / "report.json"
    begin = ("prepare", "--items", items, "--run", folder, "--size", 7,
             "--system", f"open={tmp_path / 'open.json'}",
             "--system", f"ultra={tmp_path / 'ultra.json'}")
    assert run(*begin) == 0 and run(*begin) == 1  # a run is never overwritten
    finish = ("report", "--items", items, "--run", folder, "--output", report,
              "--targets", save("goals.json", {"quality": 90}))
    assert run(*finish) == 1 and "not graded" in capsys.readouterr().err
    for judge in (1, 2, 3):
        key = json.loads((folder / "coordinator" / f"key-{judge}.json").read_text("utf-8"))
        place = folder / f"judge-{judge}"
        assert len(list(place.glob("packet-*.txt"))) == 4
        assert not any(name in path.read_text("utf-8") for path in place.glob("*.txt")
                       for name in ("open", "ultra"))
        (place / "answers" / "all.json").write_text(json.dumps({"items": [
            {"id": code, **GOOD, "meaning": 5 if system == "ultra" else 3, "evidence": ""}
            for code, (system, _) in key.items()]}), encoding="utf-8")
    packet = folder / "judge-1" / "packet-001.txt"
    text = packet.read_text("utf-8")
    packet.write_text(text + " ", "utf-8")
    assert run(*finish) == 1 and "edited" in capsys.readouterr().err
    packet.write_text(text, "utf-8")
    assert run(*finish) == 0
    made = json.loads(report.read_text("utf-8"))
    assert [row["system"] for row in made["systems"]] == ["open", "ultra"]
    assert made["systems"][0]["misquoted_evidence"] == []
    assert made["systems"][0]["targets"]["en"]["quality"]["gap"] == pytest.approx(-9)
    assert [row["language"] for row in made["comparisons"]] == ["en", "pt-BR"]
    assert made["comparisons"][0]["scales"]["meaning"]["difference"] == -40

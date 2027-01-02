"""Independent fictional controls. No output from these probes enters training."""

from collections import Counter

import pytest

from aucternis.cardcheck import issues, pair_issues
from aucternis.community import select
from aucternis.spelling import check_all


def probes(lang):
    pt = lang == "pt-BR"
    patterns = {
        "units": (
            "Mira tem 34 unidades. Zuni tem 52 unidades.",
            "Mira has 34 units. Zuni has 52 units.",
        ),
        "loan": (
            "Mira emprestou 34 ferramentas para Zuni por 52 dias.",
            "Mira lent 34 tools to Zuni for 52 days.",
        ),
        "estimate": (
            "Mira estima 34 horas. Zuni contesta isso e sugere 52 horas.",
            "Mira estimates 34 hours. Zuni disputes this and suggests 52 hours.",
        ),
        "seats": (
            "Mira pediu 52 lugares. Zuni tinha 34 lugares.",
            "Mira requested 52 seats. Zuni had 34 seats.",
        ),
    }
    states = {
        "planned, not confirmed": ("planejada, sem confirmação", "planned, not confirmed"),
        "delayed": ("adiada", "delayed"),
        "completed": ("concluída", "completed"),
        "cancelled": ("cancelada", "cancelled"),
    }
    for relation, detail in patterns.items():
        for n, (status, forms) in enumerate(states.items()):
            state = forms[0 if pt else 1]
            row = {
                "language": lang,
                "id": 500,
                "anchors": ["Mira", "Zuni", "Faron"],
                "truth": {
                    "event": "painting murals",
                    "status": status,
                    "relation": relation,
                    "values": [52, 34] if relation == "seats" else [34, 52],
                    "year": 2062,
                },
            }
            intro = (
                "Segundo o relatório R1500, em Faron, em 2062, a pintura de murais foi "
                if pt
                else "According to report R1500, in Faron in 2062, painting murals was "
            )
            sentence = intro + state + "."
            body = detail[0 if pt else 1]
            row["draft"] = sentence + " " + body
            clean = body + " " + sentence
            yield row, "clean", clean
            alternative = (
                clean.replace("tem ", "possui ")
                .replace("has ", "holds ")
                .replace("pediu ", "solicitou ")
                .replace("requested ", "asked for ")
                .replace("lent ", "loaned ")
                .replace("emprestou ", "cedeu por empréstimo ")
                .replace("estimates ", "estimated ")
                .replace("estima ", "estimou ")
            )
            yield row, "paraphrase", alternative
            yield (
                row,
                "owner",
                clean.replace("Mira", "@").replace("Zuni", "Mira").replace("@", "Zuni"),
            )
            yield row, "quantity", clean.replace("34", "@").replace("52", "34").replace("@", "52")
            yield row, "name", clean.replace("Faron", "Faro")
            yield row, "number", clean.replace("34", "35")
            yield row, "source", clean.replace("R1500", "R1501")
            yield (
                row,
                "status",
                clean.replace(state, list(states.values())[(n + 1) % 4][0 if pt else 1]),
            )
            yield (
                row,
                "certainty",
                clean.replace(" foi ", " talvez tenha sido ").replace(" was ", " might have been "),
            )
            yield (
                row,
                "condition",
                clean + (" Isso só vale se chover." if pt else " Only if it rains."),
            )
            yield row, "activity", clean.replace("murais", "casas").replace("murals", "houses")
            yield row, "addition", clean + (" Houve festa." if pt else " There was a party.")


@pytest.mark.parametrize("lang", ["pt-BR", "en"])
def test_card_errors(lang):
    for row, kind, text in probes(lang):
        defects = issues(row, text)
        if kind == "clean":
            assert not defects
        elif kind not in ("addition", "paraphrase"):
            assert defects, (kind, text)


def test_inherited_owner_error_is_excluded():
    card, _, bad = next(p for p in probes("en") if p[1] == "owner")
    row = {
        **card,
        "split": "train",
        "complete": True,
        "status": "rewritten",
        "draft": bad,
        "target": bad.replace("According to", "As stated in"),
    }
    assert not check_all(bad, row["target"], "en").findings
    assert pair_issues(row) == ["draft.relation", "target.relation"]
    assert not select([row])


if __name__ == "__main__":
    for lang in ("pt-BR", "en"):
        counts = Counter()
        for row, kind, text in probes(lang):
            guard = bool(check_all(row["draft"], text, lang).findings)
            card = bool(issues(row, text))
            counts[kind, "n"] += 1
            counts[kind, "guard"] += int(guard)
            counts[kind, "combined"] += int(guard or card)
        for kind in sorted({k for k, _ in counts}):
            print(lang, kind, *(counts[kind, k] for k in ("n", "guard", "combined")))

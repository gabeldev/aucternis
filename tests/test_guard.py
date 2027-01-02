import pytest

from aucternis.guard import check, detect_language, names, numbers


def kinds(draft, output, language=None):
    return {item.kind for item in check(draft, output, language).findings}


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        ("trinta e seis espécies e duzentos e cinco livros", "pt-BR", {"36", "205"}),
        ("12 mil pessoas, doze mil ingressos", "pt-BR", {"12000"}),
        ("1.250 alunos e R$ 3,50", "pt-BR", {"1250", "3.5"}),
        ("1,250 students and $3.50", "en", {"1250", "3.5"}),
        ("two hundred and five books, thirty-six maps", "en", {"205", "36"}),
        ("1.5 million readers", "en", {"1500000"}),
        ("uma casa e um portão", "pt-BR", set()),
        ("dois ou três dias", "pt-BR", {"2", "3"}),
    ],
)
def test_numbers_share_one_form(text, language, expected):
    assert set(numbers(text, language)) == expected


def test_changed_number_is_high():
    report = check("The council bought 12 buses in March.", "In March the council got 15 buses.")
    assert report.status == "high"
    assert {item.kind for item in report.findings} == {"number_lost", "number_added"}


@pytest.mark.parametrize(
    ("draft", "output"),
    [
        ("Metade das aulas será prática.", "50% das aulas vão ser práticas."),
        ("On the third day the soil was damp.", "Day 3 and the soil was damp."),
        ("No último trimestre foram 12 toneladas.", "Nos últimos três meses, 12 toneladas."),
        ("Chegaram vinte pessoas.", "Chegaram 20 pessoas."),
    ],
)
def test_equivalent_quantities_are_not_reported(draft, output):
    assert not {item for item in kinds(draft, output) if item.startswith("number")}


def test_dates_names_and_quotes():
    draft = 'Na terça-feira, a diretora Helena Prado disse: "não haverá corte de vagas".'
    output = 'Na quinta-feira, a diretora Marta Prado disse: "não teremos corte".'
    found = kinds(draft, output, "pt-BR")
    assert {"date_lost", "date_added", "name_lost", "name_added", "quote_changed"} <= found


def test_ordinary_words_are_not_dates():
    assert "date_added" not in kinds(
        "As apresentações são em agosto.", "Vão ser na segunda semana de agosto.", "pt-BR"
    )
    assert "date_lost" not in kinds("They march home and may stay.", "They walk home.", "en")


def test_accents_and_sentence_starts_do_not_create_names():
    assert names("Ontem choveu. Hoje não.", "pt-BR") == set()
    assert "name_lost" not in kinds("Falei com a Júlia.", "Conversei com a Julia.", "pt-BR")


def test_negation_certainty_and_attribution_ask_for_review():
    draft = "According to the service, the trains may not run."
    report = check(draft, "The trains will run.", "en")
    assert report.status == "review"
    assert {item.kind for item in report.findings} == {"negation", "uncertainty", "attribution"}


def test_language_change_and_empty_output():
    draft = "A reunião foi adiada para a próxima semana porque a sala não estava pronta."
    english = "The meeting was moved to next week because the room was not ready for it yet."
    assert "language" in kinds(draft, english)
    assert check(draft, " ").status == "high"
    assert detect_language(english) == "en"


def test_identical_text_is_clear_and_empty_draft_is_rejected():
    assert check("Nothing changed in 2021.", "Nothing changed in 2021.").status == "clear"
    with pytest.raises(ValueError, match="empty"):
        check(" ", "text")


def test_damaged_characters_are_high():
    draft = "O vidro quebrou na cozinha e o gato fugiu para a sala."
    for output in (
        "O vidro quebrou na cozinha, e o gato fugiu pra sala jÃ¡.",
        "O v\\ídro quebrou na cozinha.",
    ):
        assert "garbled" in kinds(draft, output, "pt-BR")
    assert "garbled" not in kinds(draft, "Na cozinha o vidro quebrou; o gato fugiu já.", "pt-BR")


def test_glued_scales_and_short_months_are_understood():
    draft = "A obra custa R$ 48 mil, começa em março e dura seis semanas."
    assert kinds(draft, "A obra de R$48mil dura 6 semanas e começa em mar.", "pt-BR") == set()
    assert "date_lost" in kinds(draft, "A obra de R$48mil dura 6 semanas, perto do mar.", "pt-BR")
    assert (
        kinds(
            "It opens in September with 2 million books.",
            "With 2million books, it opens in Sep.",
            "en",
        )
        == set()
    )


@pytest.mark.parametrize(
    ("draft", "output"),
    [
        ("Abre na segunda-feira, disse ela.", "Abre segunda feira, ela falou."),
        ("Fecha na quarta-feira, 14 de maio.", "Fecha dia 14/05 (quarta)."),
        ("A prova é em 9 de março de 2026.", "A prova é em 09/03/2026."),
        ("O prazo vai até sexta.", "O prazo vai ate sexta."),
        ("It closes on May 14, as planned.", "As planned, it closes on 5/14."),
        ("Pediu que ninguém chegue antes.", "Pediu pra ninguem chegar antes."),
    ],
)
def test_careless_dates_and_accents_are_understood(draft, output):
    assert kinds(draft, output) == set()


def test_wrong_short_dates_are_still_high():
    assert check("Fecha em 14 de maio.", "Fecha em 15/05.", "pt-BR").status == "high"
    assert check("Fecha em 14 de maio.", "Fecha em 14/06.", "pt-BR").status == "high"
    assert check("Fecha na quarta-feira.", "Fecha na quinta-feira.").status == "high"


@pytest.mark.parametrize(
    ("draft", "output", "language", "status"),
    [
        # A changed fact must never pass in silence.
        ("We bought 1 license for a client.", "We bought 2 licenses for a client.", "en", "review"),
        ("O desconto de 50% saiu no meio do dia.", "O desconto saiu no meio do dia.", 0, "review"),
        ("It took 10 days, then 2, then 10.", "It took 10 days, then 2, then 2.", "en", "review"),
        ("May 14 is the deadline.", "March 14 is the deadline.", "en", "high"),
        ("The deadline is 14 May.", "The deadline is 14 March.", "en", "high"),
        ("Vai de segunda a quarta.", "Vai de terça a sexta.", "pt-BR", "high"),
        ("A segunda versão sai na segunda-feira.", "A segunda versão sai logo.", 0, "review"),
        ("O navio saiu em março, em mar aberto.", "O navio saiu em mar aberto.", 0, "review"),
        ("In May, 5/10 students passed.", "In May, 10 students passed.", "en", "high"),
        ("We spoke with Dr. Smith.", "We spoke with Dr. Jones.", "en", "high"),
        ("We called Tom about it.", "We talk tomorrow about it.", "en", "high"),
        ("Falamos com a Ana hoje.", "Falamos com a analista hoje.", "pt-BR", "high"),
        ("O projeto chegou ao Pará.", "O projeto chegou para todos.", "pt-BR", "high"),
        # Faithful versions must not be reported.
        ("The event is on May 14.", "May 14 is the date of the event.", "en", "clear"),
        ("05/14 is the deadline.", "May 14 is the deadline.", "en", "clear"),
        ("In May, 5/10 students passed.", "In May, 5 out of 10 students passed.", "en", "clear"),
        ("The event is on Jan 14.", "The event is on January 14.", "en", "clear"),
        ("We spoke with Dr. Smith.", "We spoke with Doctor Smith.", "en", "clear"),
        ("Ana mora no Pará.", "A ana mora no PARA.", "pt-BR", "clear"),
        ('She said, "We can\'t wait."', "She said, “We can’t wait.”", "en", "clear"),
    ],
)
def test_reviewed_cases(draft, output, language, status):
    assert check(draft, output, language or "pt-BR").status == status


def test_english_mil_terminates():
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            "from aucternis.guard import numbers; assert numbers('a mil thick', 'en') == {}",
        ],
        check=True,
        timeout=3,
    )


def test_repeated_quantity_removed():
    assert "number_moved" in kinds("We sent 12 bags and kept 12 books.", "We sent 12 bags.", "en")


def test_negative_temperature():
    assert check("It was −8°C.", "It was 8°C.", "en").status == "high"


@pytest.mark.parametrize("text", ["(2020)-2021", "(2020) -2021", "2020-2021"])
def test_year_range(text):
    assert set(numbers(text, "en")) == {"2020", "2021"}


def test_compact_list_and_temperature():
    assert set(numbers("-5 itens\n-6 items\n-8°C\n−9 itens", "pt-BR")) == {"5", "6", "-8", "-9"}


@pytest.mark.parametrize(
    "language,first,second",
    [
        ("en", "books", "maps"),
        ("pt-BR", "livros", "mapas"),
    ],
)
def test_distinct_repeated_labels(language, first, second):
    output = f"12 {first}."
    assert "number_moved" not in kinds(f"{output} 12 {first}.", output, language)
    assert "number_moved" in kinds(f"{output} 12 {second}.", output, language)


@pytest.mark.parametrize(
    "lang,draft,rewrite,kind",
    [
        ("en", "Mara lent 12 tools to Ivo.", "Ivo lent 12 tools to Mara.", "role"),
        (
            "pt-BR",
            "Mara emprestou 12 ferramentas a Ivo.",
            "Ivo emprestou 12 ferramentas a Mara.",
            "role",
        ),
        (
            "en",
            "Mara has 12 seats. Ivo has 20 seats.",
            "Mara has 20 seats. Ivo has 12 seats.",
            "role",
        ),
        ("pt-BR", "A loja abre se houver luz.", "A loja abre.", "condition"),
        ("en", "The store opens only if approved.", "The store opens if approved.", "condition"),
        ("en", "Delivery is possible.", "Delivery is confirmed.", "certainty"),
        ("pt-BR", "A entrega foi confirmada.", "A entrega é apenas possível.", "certainty"),
    ],
)
def test_role_condition_and_certainty(lang, draft, rewrite, kind):
    assert kind in kinds(draft, rewrite, lang)


@pytest.mark.parametrize(
    "lang,draft,rewrite",
    [
        ("en", "Mara lent 12 tools to Ivo.", "Ivo borrowed 12 tools from Mara."),
        ("pt-BR", "Mara emprestou 12 ferramentas a Ivo.", "Ivo recebeu 12 ferramentas de Mara."),
        ("pt-BR", "A entrega ocorre somente se chover.", "A entrega ocorre apenas se chover."),
        ("en", "If it rains, we leave.", "We leave if it rains."),
        (
            "pt-BR",
            "O evento foi confirmado conforme relatório R900.",
            "O relatório R900 confirmou o evento.",
        ),
    ],
)
def test_equivalent_roles_and_conditions(lang, draft, rewrite):
    assert not kinds(draft, rewrite, lang)

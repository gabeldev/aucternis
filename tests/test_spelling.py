from aucternis.engine import Engine, Generation
from aucternis.spelling import check_all, unknown_words

DRAFT = "O concurso de fotografia do bairro aceita fotos tiradas com o celular até domingo."
DAMAGED = "O concrso de fotgrafia do bairr aceita fots tirads com o celualr até domingo."


def test_damaged_words_are_high():
    report = check_all(DRAFT, DAMAGED, "pt-BR")
    assert report.status == "high"
    assert "fotgrafia" in report.findings[-1].output


def test_slang_names_and_draft_words_are_accepted():
    clean = "Até domingo dá pra mandar foto de celular pro concurso de fotografia do bairro."
    assert check_all(DRAFT, clean, "pt-BR").status == "clear"
    assert unknown_words("The organisers met.", "Organisers met in Zzyzx.", "en")[0] == set()


def test_engine_rejects_damaged_rewrites():
    class Model:
        def generate(self, prompt, seed, max_tokens):
            return Generation(DAMAGED)

    assert Engine(Model(), samples=1).rewrite(DRAFT, "pt-BR").status == "kept"


def test_ordinary_words_missing_from_dictionaries_are_accepted():
    text = "We tested eSIM, gRPC, and macOS near the vendor’s, auditor’s and client’s rooms."
    assert check_all(text, text, "en").status == "clear"
    assert unknown_words("x", text, "en")[0] == set()
    verbs = "Vamos pegar o texto para revisá-lo, enviá-lo e aprová-lo hoje."
    assert unknown_words("x", verbs, "pt-BR")[0] == set()


def test_repeated_damage_counts_each_occurrence():
    output = "the " * 90 + "fotgrfia concrso celualr " * 4
    assert check_all("the photo", output, "en").findings[-1].kind == "misspelled"

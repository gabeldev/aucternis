"""Conservative checks for the closed vocabulary of the fictional training cards."""

import re
from collections import Counter
from unicodedata import normalize

EVENTS = {
    "restoring trail signs": ("restor|restaur|recuper", "sign|placa|sinal", "trail|trilha"),
    "cataloguing books": ("catalog", "book|livro"),
    "repairing boats": ("repair|repar|consert", "boat|barco|embarc"),
    "planting trees": ("plant", "tree|arvore"),
    "sewing costumes": ("sew|costur", "costume|figurino|fantasia|traje"),
    "inspecting bridges": ("inspect|inspec|vistor", "bridge|ponte"),
    "sorting parcels": ("sort|triagem|separ|classific", "parcel|package|pacote|encomenda"),
    "painting murals": ("paint|pint", "mural|murais"),
    "installing benches": ("install|instal", "bench|banco"),
    "collecting samples": ("collect|colet|recolh", "sample|amostra"),
}

STATUS = {
    "planned, not confirmed": r"plann?ed|plan|previst\w*|planejad\w*|programad\w*",
    "completed": r"completed|finished|concluid\w*|finalizad\w*|terminad\w*",
    "delayed": r"delayed|postponed|adiad\w*|postergad\w*|atrasad\w*",
    "cancelled": r"cancelled|canceled|cancelad\w*",
}
UNCONFIRMED = r"\b(?:unconfirmed|not (?:yet )?confirmed|sem confirmacao|nao confirmad\w*)\b"
HEDGE = r"\b(?:may|might|perhaps|probably|possibly|could|talvez|pode|poderia|possivelmente)\b"


def plain(text):
    return " ".join(
        normalize("NFKD", text.casefold().replace("−", "-").replace("’", "'"))
        .encode("ascii", "ignore")
        .decode()
        .split()
    )


def relation_ok(truth, left, right, text):
    """Require supported active clauses. Unrecognized paraphrases go to review."""
    a, b = truth["values"]

    def has(pattern):
        return re.search(rf"\b{pattern}\b", text) is not None

    # Never cross another number, a sentence boundary or a competing subject.
    if truth["relation"] == "loan":
        return has(
            rf"{left} (?:lent|emprestou) {a} (?:tools|ferramentas) "
            rf"(?:to|para|a) (?:a |the |equipe |team )?{right} "
            rf"(?:for|por|durante) {b} (?:days|dias)"
        )
    if truth["relation"] == "seats":
        return has(
            rf"{left} (?:requested|asked for|pediu|solicitou) {a} (?:seats|lugares|vagas)"
        ) and has(rf"{right} (?:had|tinha|dispunha de) {b}(?= (?:seats|lugares|vagas)\b|[.,;!?]|$)")
    if truth["relation"] == "estimate":
        return has(rf"{left} (?:estimates?|estimated|estima|estimou) {a} (?:hours|horas)") and has(
            rf"{right} (?:disputes?|disputed|contesta|contestou|discorda)"
            rf"(?: [a-z]+){{0,5}} (?:suggests?|suggested|sugere|sugeriu|propoe) {b}"
            rf"(?= (?:hours|horas)\b|[.,;!?]|$)"
        )
    if truth["relation"] == "units":

        def owns(owner, n):
            return has(rf"{owner}:? (?:(?:has|had|tem|tinha|com|with) )?{n} (?:units|unidades)")

        return owns(left, a) and owns(right, b)
    return False


def issues(row, text):
    truth = row["truth"]
    left, right, place = map(plain, row["anchors"])
    raw = plain(text)
    found = []
    if any(not re.search(rf"\b{name}\b", raw) for name in (left, right, place)):
        found.append("names")
    source = f"r{1000 + row['id']}"
    if not re.search(rf"\b(?:report|relatorio) {source}\b", raw):
        found.append("source")
    expected = Counter([str(truth["year"]), source, *map(str, truth["values"])])
    if Counter(re.findall(r"r?\d+", raw)) != expected or re.search(r"[-+]\d|\d%", raw):
        found.append("numbers")
    if not all(re.search(rf"\b(?:{stem})", raw) for stem in EVENTS[truth["event"]]):
        found.append("activity")
    states = {k for k, v in STATUS.items() if re.search(rf"\b(?:{v})\b", raw)}
    if states != {truth["status"]}:
        found.append("status")
    planned = truth["status"] == "planned, not confirmed"
    rest = re.sub(UNCONFIRMED, "", raw)
    if (
        planned != (rest != raw)
        or re.search(HEDGE, rest)
        or re.search(r"\b(?:not|never|nao|nunca|unless|if|caso|se)\b|n't\b", rest)
        or (planned and re.search(r"\b(?:confirmed|confirmad\w*)\b", rest))
    ):
        found.append("certainty")
    if not relation_ok(truth, left, right, raw):
        found.append("relation")
    return found


def pair_issues(row):
    return [
        f"{field}.{problem}" for field in ("draft", "target") for problem in issues(row, row[field])
    ]

"""Semantic Guard: local checks that a rewrite kept the facts of its draft.

The rules compare things that can be matched without a model: numbers, dates, names,
quotations, negation, certainty and attribution. A finding is a prompt to review, not
proof of an error, and a clean report does not prove that the meaning survived.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Literal

Severity = Literal["review", "high"]

_UNITS_PT = {
    "zero": 0,
    "um": 1,
    "uma": 1,
    "dois": 2,
    "duas": 2,
    "três": 3,
    "quatro": 4,
    "cinco": 5,
    "seis": 6,
    "sete": 7,
    "oito": 8,
    "nove": 9,
    "dez": 10,
    "onze": 11,
    "doze": 12,
    "treze": 13,
    "quatorze": 14,
    "catorze": 14,
    "quinze": 15,
    "dezesseis": 16,
    "dezessete": 17,
    "dezoito": 18,
    "dezenove": 19,
}
_TENS_PT = {
    "vinte": 20,
    "trinta": 30,
    "quarenta": 40,
    "cinquenta": 50,
    "sessenta": 60,
    "setenta": 70,
    "oitenta": 80,
    "noventa": 90,
}
_HUNDREDS_PT = {
    "cem": 100,
    "cento": 100,
    "duzentos": 200,
    "duzentas": 200,
    "trezentos": 300,
    "trezentas": 300,
    "quatrocentos": 400,
    "quatrocentas": 400,
    "quinhentos": 500,
    "quinhentas": 500,
    "seiscentos": 600,
    "seiscentas": 600,
    "setecentos": 700,
    "setecentas": 700,
    "oitocentos": 800,
    "oitocentas": 800,
    "novecentos": 900,
    "novecentas": 900,
}
_UNITS_EN = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}
_TENS_EN = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}
_SCALES = {
    "pt-BR": {"mil": 1000, "milhão": 10**6, "milhões": 10**6, "bilhão": 10**9, "bilhões": 10**9},
    "en": {"thousand": 1000, "million": 10**6, "billion": 10**9},
}
# "um", "uma" and "one" are usually articles or pronouns, never quantities on their own.
_WEAK = {"um", "uma", "one"}

_CALENDAR = {
    "pt-BR": {
        "segunda-feira": "mon",
        "terça-feira": "tue",
        "quarta-feira": "wed",
        "quinta-feira": "thu",
        "sexta-feira": "fri",
        "sábado": "sat",
        "sábados": "sat",
        "domingo": "sun",
        "domingos": "sun",
        "janeiro": "jan",
        "fevereiro": "feb",
        "março": "mar",
        "abril": "apr",
        "maio": "may",
        "junho": "jun",
        "julho": "jul",
        "agosto": "aug",
        "setembro": "sep",
        "outubro": "oct",
        "novembro": "nov",
        "dezembro": "dec",
    },
    "en": {
        "monday": "mon",
        "tuesday": "tue",
        "wednesday": "wed",
        "thursday": "thu",
        "friday": "fri",
        "saturday": "sat",
        "sunday": "sun",
        "mondays": "mon",
        "tuesdays": "tue",
        "wednesdays": "wed",
        "thursdays": "thu",
        "fridays": "fri",
        "saturdays": "sat",
        "sundays": "sun",
        "january": "jan",
        "february": "feb",
        "april": "apr",
        "june": "jun",
        "july": "jul",
        "august": "aug",
        "september": "sep",
        "october": "oct",
        "november": "nov",
        "december": "dec",
    },
}
_CUES = {
    "pt-BR": {
        "negation": r"não|nao|nunca|jamais|nenhum|nenhuma|ninguém|ninguem|nem|sem|tampouco",
        "uncertainty": (
            r"pode|podem|poderá|poderão|poderia|poderiam|deve|devem|deverá|deverão|talvez|"
            r"provavelmente|possivelmente|prevista|previsto|previstas|previstos|prevê|previsão|"
            r"expectativa|estima|estimativa|parece|parecem|aparentemente|teria|teriam|espera-se"
        ),
        "attribution": (
            r"segundo|conforme|de acordo com|informou|informaram|informa|disse|disseram|diz|"
            r"afirmou|afirmaram|afirma|anunciou|anunciaram|relatou|relataram|explicou|contou|contaram|falou|falaram|"
            r"declarou|confirmou|comunicou|comunica|divulgou|para el[ea]s?|apontam|aponta"
        ),
    },
    "en": {
        "negation": (
            r"not|no|never|none|nobody|nothing|neither|nor|without|cannot|unable|\w+n['’]t"
        ),
        "uncertainty": (
            r"may|might|could|should|expected|expects|expect|possibly|probably|perhaps|likely|"
            r"appears?|appeared|seems?|seemed|estimated?|planned|hopes?|scheduled|apparently"
        ),
        "attribution": (
            r"according to|said|says|say|reported|reports|told|announced|announces|stated|"
            r"confirmed|explained|claimed|noted|apparently"
        ),
    },
}
_PT_HINT = re.compile(
    r"\b(?:não|que|uma|para|com|dos|das|pela|pelo|foi|são|está|é|em|os|ao)\b", re.I
)
_EN_HINT = re.compile(r"\b(?:the|and|of|to|is|was|that|with|for|were|have|has|it|at|by)\b", re.I)
_TOKEN = re.compile(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*")
_NUMERAL = re.compile(r"(?:(?<!\w)[-\u2212])?\d+(?:[.,]\d+)*")
_QUOTE = re.compile(r'"([^"\n]{2,})"|“([^”\n]{2,})”|«([^»\n]{2,})»')


# Byte sequences left by broken decoding, stray escapes inside words, soft hyphens.
_BROKEN = re.compile(r"Ã[\x80-\xbf©£¡¢§ª³º¼\u0192]|Â[\x80-\xbf]|�|\w\\+\w|\\[^\W\d_]|\u00ad")


@dataclass(frozen=True)
class Finding:
    kind: str
    severity: Severity
    message: str
    draft: str = ""
    output: str = ""


@dataclass(frozen=True)
class GuardReport:
    language: str
    findings: tuple[Finding, ...]

    @property
    def status(self) -> Literal["clear", "review", "high"]:
        if any(item.severity == "high" for item in self.findings):
            return "high"
        return "review" if self.findings else "clear"

    def as_dict(self) -> dict:
        return {
            "language": self.language,
            "status": self.status,
            "findings": [asdict(item) for item in self.findings],
        }


def detect_language(text: str) -> str:
    """Choose between the two supported languages using frequent function words."""
    portuguese, english = len(_PT_HINT.findall(text)), len(_EN_HINT.findall(text))
    if portuguese != english:
        return "pt-BR" if portuguese > english else "en"
    tokens = _TOKEN.findall(text.lower())
    endings = sum(bool(re.search(r"(?:[aeo]s?|[aeo]m|ão|ões)$", item)) for item in tokens)
    return "pt-BR" if tokens and endings / len(tokens) >= 0.6 else "en"


def _numeral(value: str, language: str) -> str:
    """Normalize thousands and decimal marks to a canonical decimal string."""
    if value.startswith(("-", "\u2212")):
        return "-" + _numeral(value[1:], language)
    thousands, decimal = (".", ",") if language == "pt-BR" else (",", ".")
    if re.fullmatch(rf"\d{{1,3}}(?:{re.escape(thousands)}\d{{3}})+", value):
        return value.replace(thousands, "")
    if value.count(decimal) == 1 and thousands not in value:
        whole, fraction = value.split(decimal)
        fraction = fraction.rstrip("0")
        return f"{int(whole)}.{fraction}" if fraction else str(int(whole))
    return str(int(value)) if value.isdigit() else value


def _spoken(text: str, language: str) -> list[str]:
    """Read number words such as "trinta e seis" or "two hundred and five"."""
    if language == "pt-BR":
        small, joiner = {**_UNITS_PT, **_TENS_PT, **_HUNDREDS_PT}, "e"
    else:
        small, joiner = {**_UNITS_EN, **_TENS_EN, "hundred": 100}, "and"
    scales = _SCALES[language]
    found: list[str] = []
    for clause in re.split(r"[^\w\s'’-]+|\d+", text.lower()):
        tokens = re.findall(r"[^\W\d_]+", clause)
        position = 0
        while position < len(tokens):
            if tokens[position] not in small and not (
                language == "pt-BR" and tokens[position] == "mil"
            ):
                position += 1
                continue
            start, total, group, last = position, 0, 0, None
            while position < len(tokens):
                token = tokens[position]
                if token in scales:
                    total += max(group, 1) * scales[token]
                    group, last = 0, None
                elif token == "hundred":
                    group = max(group, 1) * 100
                    last = 100
                elif token in small:
                    value = small[token]
                    if last is not None and not (value < 10 <= last or value < 100 <= last):
                        break
                    group += value
                    last = value
                elif (
                    token == joiner
                    and position + 1 < len(tokens)
                    and position > start
                    and (tokens[position + 1] in small or tokens[position + 1] in scales)
                    and (last is None or last >= 20)
                ):
                    pass
                else:
                    break
                position += 1
            if position - start > 1 or tokens[start] not in _WEAK:
                found.append(str(total + group))
    return found


def _scaled(text: str, language: str) -> tuple[str, list[str]]:
    """Read digits followed by a scale word, such as "12 mil", and remove them."""
    values = []

    def read(match: re.Match[str]) -> str:
        base = _numeral(match[1], language)
        try:
            number = round(float(base) * _SCALES[language][match[2].lower()], 6)
        except ValueError:
            return match[0]
        values.append(str(int(number)) if number == int(number) else str(number))
        return " "

    words = "|".join(_SCALES[language])
    return re.sub(rf"({_NUMERAL.pattern})\s*({words})\b", read, text, flags=re.I), values


def numbers(text: str, language: str) -> Counter[str]:
    """Count quantities, with digits and number words in one form."""
    # Compact item lists and parenthesized year ranges use ASCII hyphens as separators.
    text = re.sub(r"(?im)^([ \t]*)-(?=\d+[ \t]+(?:itens|items?)\b)", r"\1", text)
    text = re.sub(r"(\(\d{4}\)\s*)-(?=\d{4}\b)", r"\1 ", text)
    rest, values = _scaled(text, language)
    values += [_numeral(item, language) for item in _NUMERAL.findall(rest)]
    values += _spoken(rest, language)
    return Counter(values)


# Words that state a quantity without a numeral. They excuse a difference but never create one.
_IMPLIED = {
    "pt-BR": {
        "1": r"único|única",
        "2": r"ambos|ambas|segundo|casal|dupla|bimestre",
        "3": r"terceir[oa]|trimestre|trimestral",
        "4": r"quarto|quadrimestre",
        "5": r"quinto",
        "6": r"sexto|semestre",
        "50": r"metade",
        "30": r"meia hora",
        "12": r"meio-dia|dúzia",
        "0.5": r"metade",
    },
    "en": {
        "1": r"single",
        "2": r"both|couple|pair|twice",
        "3": r"third|quarter",
        "4": r"fourth",
        "5": r"fifth",
        "6": r"sixth",
        "10": r"tenth|decade",
        "50": r"half",
        "30": r"half an hour|half-hour",
        "12": r"noon|dozen",
        "0.5": r"half",
    },
}
# These have other meanings so often that the difference is still shown, with less weight.
_VAGUE = {
    "pt-BR": {
        "1": r"um|uma",
        "2": r"segunda|par|a gente|nós",
        "4": r"quarta",
        "5": r"quinta",
        "6": r"sexta",
        "50": r"meio|meia",
        "0.5": r"meio|meia",
    },
    "en": {"1": r"one|a|an", "2": r"second|either|we"},
}


def _stated(values: Iterable[str], other: str, table: dict[str, str]) -> set[str]:
    """Values that the other text may state in words."""
    return {v for v in values if v in table and re.search(rf"\b(?:{table[v]})\b", other, re.I)}


def _calendar(text: str, language: str) -> set[str]:
    table = _CALENDAR[language]
    lowered = text.lower()
    found = {table[item] for item in re.findall(r"[^\W\d_]+(?:-feira)?", lowered) if item in table}
    if language == "pt-BR":
        for short, full in (
            ("segunda", "mon"),
            ("quarta", "wed"),
            ("quinta", "thu"),
            ("sexta", "fri"),
        ):
            if re.search(
                rf"\b(?:n[ao]|até|nesta|desta|próxima|toda)\s+{short}\b"
                rf"(?=\s*(?:[.,;)]|$|de manhã|à))"
                rf"|\b{short}\s+(?:a|à|e|ou|até)\s+(?:{_BARE})\b|\b(?:{_BARE})\s+(?:a|à|ou)\s+{short}\b",
                lowered,
            ):
                found.add(full)
        if re.search(r"\bterça\b", lowered):
            found.add("tue")
    else:
        # "march" and "may" are ordinary words unless capitalized inside a sentence.
        found |= {
            (m[0] or m[1]).lower()[:3]
            for m in re.findall(
                r"(?<=[a-z,\d(] )(May|March)\b|\b(May|March)(?= \d|, \d)", text.replace("(", "( ")
            )
        }
    return found


_BARE = "segunda|terça|quarta|quinta|sexta|sábado|domingo"
_SHORT = {
    "pt-BR": "jan fev mar abr mai jun jul ago set out nov dez",
    "en": "jan feb mar apr may jun jul aug sep oct nov dec",
}


def _informal(text: str, language: str) -> tuple[set[str], set[str]]:
    """Days and months in short or careless form: the plain ones and the doubtful ones.

    They excuse a difference or lower its weight, but never create one.
    """
    short, plain, english = _SHORT[language].split(), _fold(text), _SHORT["en"].split()
    sure, doubtful = set(), set()
    for name, value in zip(short, english, strict=True):
        if re.search(rf"\d[ /-](?:de )?{name}\b|\b{name}\.? \d", plain):
            sure.add(value)
        elif re.search(rf"\b(?:em|de|desde|ate|on|in|of|from|since|until|by) {name}\b", plain):
            closed = re.search(rf"\b{name}\b(?=\s*(?:[.,;)]|$|[a-z]+ \d))", plain)
            (sure if closed else doubtful).add(value)
    for word, value in _CALENDAR[language].items():
        full = _fold(word)
        stem = full.removesuffix("-feira")
        if stem == full:
            if re.search(rf"\b{full}\b", plain):
                sure.add(value)
        elif re.search(rf"\b{stem}(?:[- ]feira\b|\b(?=\s*(?:[^\w\s]|$|\d|dia\b)))", plain):
            sure.add(value)
        elif re.search(rf"\b{stem}\b", plain):
            doubtful.add(value)
    if language == "en":
        doubtful |= {m[:3].lower() for m in re.findall(r"\b(?:May|March)\b", text)}
        short_days = re.findall(r"\b(mon|tue|wed|thu|fri|sat|sun)(?:s|r|rs)?\b", plain)
        doubtful |= set(short_days)
    return sure, doubtful


def _written_dates(text: str, other: str, language: str) -> str:
    """Spell out dates such as 14/05, if the other text has the same day and month in words."""
    months, plain = _SHORT["en"].split(), _fold(other)
    table = {**_CALENDAR[language], **({"march": "mar", "may": "may"} if language == "en" else {})}
    words = {value: word for word, value in table.items()}

    def spell(match: re.Match[str]) -> str:
        first, second = int(match[1]), int(match[2])
        orders = [(first, second)] if language == "pt-BR" else [(second, first), (first, second)]
        for day, month in orders:
            if not (1 <= day <= 31 and 1 <= month <= 12):
                continue
            name = words[months[month - 1]]
            known = _fold(name)
            if re.search(rf"\b0?{day}(?:st|nd|rd|th|o)? (?:de |of )?{known}\b", plain) or re.search(
                rf"\b{known} 0?{day}\b", plain
            ):
                return f"{day} {name.title() if language == 'en' else name} {match[3] or ''}"
        return match[0]

    return re.sub(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])", spell, text)


def _strip_accents(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text)
    return "".join(char for char in plain if not unicodedata.combining(char))


def _fold(text: str) -> str:
    return _strip_accents(text.lower())


def _plain_marks(text: str) -> str:
    """One form for typographic quotation marks, apostrophes and spaces."""
    return re.sub(r"\s+", " ", text.translate(str.maketrans("’‘“”«»", '\'\'""""')))


_TITLES = r"(?:dr|dra|mr|mrs|ms|prof|profa|sr|sra|st|doctor|doutor|doutora|senhor|senhora)"


def names(text: str, language: str) -> set[str]:
    """Capitalized words away from a sentence start, without calendar words."""
    found = set()
    for match in _TOKEN.finditer(text):
        word = match[0]
        if not word[0].isupper() or len(word) < 2:
            continue
        before = text[: match.start()].rstrip(" \t\"“'‘(")
        titled = re.search(rf"\b{_TITLES}\.$", before, re.I)
        if re.fullmatch(_TITLES, word, re.I):
            continue
        if not before or (before[-1] in ".!?:\n…" and not titled):
            continue
        if "\n" in text[len(before) : match.start()] or word.lower() in _SHORT[language].split():
            continue
        if word.lower() in _CALENDAR[language] or word.lower() in {"march", "may"}:
            continue
        if language == "en" and (word == "I" or word.startswith(("I'", "I’"))):
            continue
        found.add(word)
    return found


def _has_name(name: str, text: str) -> bool:
    """Accept another case or a missing accent, but not "para" for "Pará"."""
    # Longer names may gain an ending, as in Brazil and Brazilian.
    end = "" if len(name) >= 5 else r"(?:['’]?s)?\b"
    if re.search(rf"\b{re.escape(name)}{end}", text, re.I):
        return True
    plain = _strip_accents(name)
    forms = "|".join(re.escape(item) for item in {plain, plain.upper(), plain.capitalize()})
    return bool(re.search(rf"\b(?:{forms}){end}", _strip_accents(text)))


def _words(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


def _cue_hits(text: str, pattern: str) -> list[str]:
    return [item.lower() for item in re.findall(rf"\b(?:{pattern})\b", text, flags=re.I)]


def _listed(items: Iterable[str]) -> str:
    return ", ".join(sorted(items))


def _distinct_labels(text: str, language: str, repeated: set[str]) -> set[str]:
    """Use the next word as a rough label, without attempting to parse noun phrases."""
    labels: dict[str, set[str]] = {}
    for match in re.finditer(rf"({_NUMERAL.pattern})\s+([^\W\d_]+)", text):
        value = _numeral(match[1], language)
        label = match[2].casefold()
        if value in repeated and label not in {"and", "or", "of", "e", "ou", "de"}:
            labels.setdefault(value, set()).add(label)
    return {key for key, words in labels.items() if len(words) > 1}


_CONDITIONS = {
    "en": (r"only if|provided that|as long as|on condition that", r"unless", r"if"),
    "pt-BR": (
        r"(?:somente|apenas|só) se|desde que|contanto que",
        r"a menos que|salvo se",
        r"(?<!-)se|caso haja|caso seja|caso tenha",
    ),
}


def _conditions(text, language):
    pattern = "|".join(rf"\b({item})\b" for item in _CONDITIONS[language])
    return Counter(m.lastindex for m in re.finditer(pattern, text, re.I))


def _relations(text):
    """Explicit named actors in direct clauses, including sentence-initial names."""
    actor = r"\b([A-ZÀ-ÖØ-Þ][^\W\d_]+)"
    amounts = {}
    for match in re.finditer(
        actor + r" (has|had|tem|tinha|requested|pediu|solicitou|"
        r"estima|estimou|estimates|estimated) (\d+)\b",
        text,
    ):
        person, verb, number = match.groups()
        action = (
            "request"
            if verb in {"requested", "pediu", "solicitou"}
            else "estimate"
            if verb.startswith("estim")
            else "owns"
        )
        amounts.setdefault((person, action), Counter())[number] += 1
    transfers = set()
    for match in re.finditer(
        actor + r" (lent|emprestou|sent|enviou|gave|deu|borrowed|"
        r"recebeu|received) (?:[\w-]+ ){0,6}?(to|from|a|para|à|de) "
        r"(?:(?:o|a) )?" + actor,
        text,
    ):
        left, verb, prep, right = match.groups()
        if verb in {"received", "recebeu", "borrowed"}:
            if prep in {"from", "de"}:
                transfers.add((right, left))
        elif prep not in {"from", "de"}:
            transfers.add((left, right))
    return amounts, transfers


def _changed_roles(draft, output):
    before, sent = _relations(draft)
    after, now = _relations(output)
    return any(before[k] != after[k] for k in before.keys() & after.keys()) or any(
        (y, x) in now - sent for x, y in sent - now
    )


def _certainty(text):
    patterns = (
        r"possible|possibly|might|perhaps|could|possível|talvez|poderia|possivelmente",
        r"confirmed|definite|guaranteed|confirmad[oa]s?|garantid[oa]s?|certamente",
        r"planned|scheduled|planejad[oa]s?|previst[oa]s?",
        r"completed|finished|concluíd[oa]s?|finalizad[oa]s?",
        r"cancelled|canceled|cancelad[oa]s?",
        r"postponed|delayed|adiad[oa]s?|atrasad[oa]s?",
    )
    return {i for i, pattern in enumerate(patterns) if _cue_hits(text, pattern)}


def check(draft: str, output: str, language: str | None = None) -> GuardReport:
    """Compare a rewrite with its draft and list differences worth reviewing."""
    if not draft.strip():
        raise ValueError("the draft is empty")
    lang = language or detect_language(draft)
    if lang not in _CUES:
        raise ValueError("language must be pt-BR or en")
    if not output.strip():
        return GuardReport(lang, (Finding("empty", "high", "The rewrite is empty."),))
    if draft.strip() == output.strip():
        return GuardReport(lang, ())
    found: list[Finding] = []
    if len(_words(output)) >= 12 and detect_language(output) != lang:
        found.append(Finding("language", "high", "The rewrite changed language."))

    if _BROKEN.search(output) and not _BROKEN.search(draft):
        found.append(Finding("garbled", "high", "The rewrite has damaged characters."))

    old_dates = _written_dates(draft, output, lang)
    new_dates = _written_dates(output, draft, lang)
    before, after = numbers(old_dates, lang), numbers(new_dates, lang)
    for source, kind, missing, other, message in (
        (draft, "number_lost", before.keys() - after.keys(), output, "A number is missing."),
        (output, "number_added", after.keys() - before.keys(), draft, "A number is new."),
    ):
        missing = missing - _stated(missing, other, _IMPLIED[lang])
        vague = _stated(missing, other, _VAGUE[lang])
        for values, severity in ((missing - vague, "high"), (vague, "review")):
            if values:
                sides = (_listed(values), "") if source is draft else ("", _listed(values))
                found.append(Finding(kind, severity, message, *sides))
    fewer = {n for n in before.keys() & after.keys() if before[n] > after[n]}
    more = {n for n in before.keys() & after.keys() if before[n] < after[n]}
    if fewer and not more:
        fewer = _distinct_labels(old_dates, lang, fewer)
    elif more and not fewer:
        more = _distinct_labels(new_dates, lang, more)
    if fewer or more:
        found.append(
            Finding(
                "number_moved", "review", "Repeated numbers differ.", _listed(fewer), _listed(more)
            )
        )

    days_before, days_after = _calendar(old_dates, lang), _calendar(new_dates, lang)
    for source, kind, missing, other, message in (
        (draft, "date_lost", days_before - days_after, new_dates, "A day or month is missing."),
        (output, "date_added", days_after - days_before, old_dates, "A day or month is new."),
    ):
        sure, doubtful = _informal(other, lang)
        missing = missing - sure
        for values, severity in ((missing - doubtful, "high"), (missing & doubtful, "review")):
            if values:
                sides = (_listed(values), "") if source is draft else ("", _listed(values))
                found.append(Finding(kind, severity, message, *sides))

    gone = {n for n in names(draft, lang) if not _has_name(n, output)}
    new = {n for n in names(output, lang) if not _has_name(n, draft)}
    if gone:
        found.append(Finding("name_lost", "high", "A name is missing.", draft=_listed(gone)))
    if new:
        found.append(Finding("name_added", "high", "A name is new.", output=_listed(new)))

    flat = _plain_marks(output)
    for groups in _QUOTE.findall(draft):
        quote = next(item for item in groups if item).strip()
        if _plain_marks(quote).rstrip(".,;") not in flat:
            found.append(Finding("quote_changed", "high", "A quotation changed.", draft=quote))

    if _changed_roles(draft, output):
        found.append(Finding("role", "high", "A named actor or associated amount changed."))
    if _conditions(draft, lang) != _conditions(output, lang):
        found.append(Finding("condition", "review", "A condition may have changed."))
    prior, current = _certainty(draft), _certainty(output)
    if (
        (prior and current and prior != current)
        or (0 in prior) != (0 in current)
        and (
            not _cue_hits(draft, _CUES[lang]["uncertainty"])
            and not _cue_hits(output, _CUES[lang]["uncertainty"])
        )
    ):
        found.append(Finding("certainty", "review", "The stated commitment or status changed."))

    labels = {
        "negation": ("Negation differs.", True),
        "uncertainty": ("The degree of certainty may differ.", False),
        "attribution": ("Who said it may be missing.", False),
    }
    for kind, (message, both) in labels.items():
        old, now = _cue_hits(draft, _CUES[lang][kind]), _cue_hits(output, _CUES[lang][kind])
        if (old and not now) or (both and now and not old):
            found.append(Finding(kind, "review", message, _listed(set(old)), _listed(set(now))))

    ratio = len(_words(output)) / max(1, len(_words(draft)))
    if ratio < 0.6 and len(_words(draft)) >= 20:
        found.append(Finding("shortened", "review", "The rewrite is much shorter than the draft."))
    elif ratio > 1.6:
        found.append(Finding("expanded", "review", "The rewrite is much longer than the draft."))
    return GuardReport(lang, tuple(found))

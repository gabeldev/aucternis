import socket

import pytest

from aucternis.engine import Engine, Generation
from aucternis.guard import check, restore_quotations
from aucternis.server import make_server

DRAFT = 'According to Ana Reis, "children are welcome, provided they come with an adult".'


@pytest.mark.parametrize("output, expected", [
    ('"Children can come, provided they come with an adult," says Ana Reis.',
     '"Children are welcome, provided they come with an adult," says Ana Reis.'),
    ("Ana Reis says “children are welcome if they come with an adult”.",
     "Ana Reis says “children are welcome, provided they come with an adult”."),
    ("'Kids may come if an adult is with them', says Ana Reis.",
     '"Children are welcome, provided they come with an adult", says Ana Reis.'),
])
def test_a_paraphrased_quotation_gets_its_words_back(output, expected):
    made = restore_quotations(DRAFT, output)
    assert made == expected
    assert not [f for f in check(DRAFT, made, "en").findings if f.kind == "quote_changed"]


@pytest.mark.parametrize("output", [
    'Ana Reis says "the gate opens at nine".',  # another sentence, not a paraphrase
    "Ana Reis says children may come with an adult.",  # the marks are gone
    '"Children are welcome," says Ana Reis, "provided they come with an adult."',  # split
    'Ana Reis says children "are welcome, provided they come with an adult".',  # part outside
    'Children "can come, provided they come with an adult", says Ana Reis.',
])
def test_an_unclear_quotation_is_left_for_the_check(output):
    assert restore_quotations(DRAFT, output) == output


def test_two_quotations_keep_their_own_words():
    draft = 'Ana said "the north gate opens at nine". Rui said "the south gate stays closed".'
    output = 'Rui said "the south gate remains closed". Ana said "the north gate opens at 9".'
    assert restore_quotations(draft, output) == (
        'Rui said "the south gate stays closed". Ana said "the north gate opens at nine".')


def test_a_changed_word_inside_a_quotation_is_still_reported():
    output = DRAFT.replace("welcome", "forbidden")
    assert "quote_changed" in {f.kind for f in check(DRAFT, output, "en").findings}


def test_the_engine_restores_quotations_before_the_check():
    class Paraphraser:
        def generate(self, prompt, seed, max_tokens):
            text = 'Ana Reis says "children can come, provided they come with an adult".'
            return Generation(text)

    made = Engine(Paraphraser(), samples=1).rewrite(DRAFT, "en")
    assert made.status != "kept"
    assert '"children are welcome, provided they come with an adult"' in made.text


def test_a_refusal_reaches_a_client_that_sent_a_body_without_a_usable_length():
    from threading import Thread

    server = make_server(None, 0)
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        for _ in range(10):
            with socket.create_connection(server.server_address, 5) as client:
                client.sendall(b"POST /v1/guard HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                               b"Content-Type: application/json\r\nContent-Length: x\r\n\r\n"
                               + b"y" * 200_000)
                answer = b""
                while chunk := client.recv(65536):
                    answer += chunk
                assert b" 411 " in answer.split(b"\r\n")[0]
    finally:
        server.shutdown()
        server.server_close()

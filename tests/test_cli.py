import io
import sys

from aucternis.cli import main


def test_guard_cannot_read_both_files_from_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["aucternis", "guard", "-", "-"])
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"draft")))
    assert main() == 1
    assert "stdin" in capsys.readouterr().err

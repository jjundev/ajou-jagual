import sys

import pytest
from pathlib import Path

_here = str(Path(__file__).resolve().parent)
if _here not in sys.path:
    sys.path.insert(0, _here)


@pytest.fixture
def windows_text_writes(monkeypatch):
    # Simulate the implicit text-mode newline used by the old Windows writer.
    native_open = Path.open

    def crlf_open(self, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        if "w" in mode and "b" not in mode and newline is None:
            newline = "\r\n"
        return native_open(self, mode, buffering, encoding, errors, newline)

    monkeypatch.setattr(Path, "open", crlf_open)

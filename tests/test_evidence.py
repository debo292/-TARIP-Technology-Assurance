import pytest
from core.evidence import extract_text, evidence_snippets

def test_extracts_text():
    assert extract_text("sample.txt",b"hello evidence")=="hello evidence"

def test_rejects_unknown_extension():
    with pytest.raises(ValueError): extract_text("sample.exe",b"x")

def test_evidence_snippets():
    result=evidence_snippets("Access review completed\nNo other detail",["access"])
    assert result[0]["line_reference"]==1

from io import BytesIO
from types import SimpleNamespace

import pytest

from backend.app.services import document_service
from backend.app.services.chunking_service import chunk_text
from backend.app.services.preference_merge_service import merge_preferences


def upload_file(name, payload):
    return SimpleNamespace(filename=name, file=BytesIO(payload))


def test_upload_accepts_pdf_and_uses_generated_filename(tmp_path, monkeypatch):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)

    stored_name, original_name = document_service.save_uploaded_file(
        upload_file("lecture.pdf", b"%PDF-1.7 sample pdf bytes")
    )

    assert stored_name.endswith(".pdf")
    assert stored_name != original_name
    assert original_name == "lecture.pdf"
    assert (tmp_path / stored_name).read_bytes().startswith(b"%PDF-")


def test_upload_rejects_unsupported_extension(tmp_path, monkeypatch):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)

    with pytest.raises(ValueError, match="Only PDF and PPTX"):
        document_service.save_uploaded_file(upload_file("notes.txt", b"plain text"))

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("filename", "payload"),
    [
        ("fake.pdf", b"not a pdf"),
        ("fake.pptx", b"not a zip archive"),
    ],
)
def test_upload_rejects_mismatched_file_signature(filename, payload, tmp_path, monkeypatch):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)

    with pytest.raises(ValueError, match="does not match"):
        document_service.save_uploaded_file(upload_file(filename, payload))

    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_files_over_configured_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(document_service, "MAX_UPLOAD_SIZE_BYTES", 12)

    with pytest.raises(ValueError, match="exceeds the 12-byte limit"):
        document_service.save_uploaded_file(
            upload_file("large.pdf", b"%PDF-" + b"x" * 20)
        )

    assert list(tmp_path.iterdir()) == []


def test_chunking_preserves_overlap_and_respects_chunk_size():
    chunks = chunk_text("abcdefghij", chunk_size=6, chunk_overlap=2)

    assert chunks == ["abcdef", "efghij"]
    assert all(len(chunk) <= 6 for chunk in chunks)


def test_chunking_rejects_invalid_overlap():
    with pytest.raises(ValueError, match="smaller than chunk_size"):
        chunk_text("some text", chunk_size=5, chunk_overlap=5)


def test_request_specific_depth_does_not_change_saved_preferences():
    saved = {
        "preferred_language": "Hinglish",
        "explanation_style": "simple",
        "learning_profile": {"level": "intermediate", "depth": "balanced"},
    }

    merged = merge_preferences(saved, "Explain this in detail for this question.")

    assert merged["preferred_language"] == "Hinglish"
    assert merged["response_strategy"]["depth"] == "detailed"
    assert merged["response_strategy"]["scope"] == "current_query"
    assert merged["learning_signal"]["persisted"] is False
    assert saved["learning_profile"]["depth"] == "balanced"


def test_explicit_permanent_language_request_is_detected_without_auto_persisting():
    merged = merge_preferences(
        {"preferred_language": "English", "learning_profile": {}},
        "From now on, always explain in Hinglish.",
    )

    assert merged["preference_change_request"] == {
        "field": "preferred_language",
        "value": "Hinglish",
    }
    assert merged["change_scope"] == "explicit_permanent_request"
    assert merged["learning_signal"]["persisted"] is False

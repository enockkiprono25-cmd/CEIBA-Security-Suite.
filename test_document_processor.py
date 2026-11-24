from pathlib import Path

import pytest
from docx import Document
from pptx import Presentation
from pypdf import PdfWriter

import academic.document_processor as processor


def test_extracts_docx_text(tmp_path):
    path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("Information Security Governance")
    document.save(path)

    result = processor.extract_text(path)

    assert "Information Security Governance" in result


def test_extracts_docx_table_text(tmp_path):
    path = tmp_path / "table.docx"

    document = Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Access Control"
    table.cell(0, 1).text = "Authentication"
    document.save(path)

    result = processor.extract_text(path)

    assert "Access Control" in result
    assert "Authentication" in result


def test_extracts_pptx_text(tmp_path):
    path = tmp_path / "sample.pptx"

    presentation = Presentation()
    slide = presentation.slides.add_slide(
        presentation.slide_layouts[5]
    )
    textbox = slide.shapes.add_textbox(
        100000, 100000, 5000000, 1000000
    )
    textbox.text = "Network Security Fundamentals"
    presentation.save(path)

    result = processor.extract_text(path)

    assert "[SLIDE 1]" in result
    assert "Network Security Fundamentals" in result


def test_extracts_pdf_pages_and_text(tmp_path, monkeypatch):
    path = tmp_path / "sample.pdf"
    path.write_bytes(b"%PDF-1.7\n")

    class FakePage:
        def extract_text(self):
            return "PDF security lesson"

    class FakeReader:
        is_encrypted = False
        pages = [FakePage(), FakePage()]

        def __init__(self, file_path, strict=False):
            pass

    monkeypatch.setattr(processor, "PdfReader", FakeReader)

    result = processor.extract_text(path)

    assert "[PAGE 1]" in result
    assert "[PAGE 2]" in result
    assert "PDF security lesson" in result


def test_rejects_unsupported_extension(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("Unsupported document")

    with pytest.raises(processor.DocumentProcessingError):
        processor.extract_text(path)


def test_rejects_missing_file(tmp_path):
    path = tmp_path / "missing.pdf"

    with pytest.raises(processor.DocumentProcessingError):
        processor.extract_text(path)


def test_rejects_empty_document(tmp_path):
    path = tmp_path / "empty.docx"

    Document().save(path)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="No readable text"
    ):
        processor.extract_text(path)


def test_rejects_password_protected_pdf(tmp_path):
    path = tmp_path / "encrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    writer.encrypt("test-password")

    with path.open("wb") as file:
        writer.write(file)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="Password-protected"
    ):
        processor.extract_text(path)


def test_rejects_extracted_text_over_limit(tmp_path, monkeypatch):
    path = tmp_path / "large.pdf"
    path.write_bytes(b"%PDF-1.7\n")

    monkeypatch.setattr(
        processor,
        "extract_pdf",
        lambda path: "A" * (
            processor.MAX_EXTRACTED_CHARACTERS + 1
        )
    )

    with pytest.raises(
        processor.DocumentProcessingError,
        match="exceeds"
    ):
        processor.extract_text(path)


def test_rejects_non_file_path(tmp_path):
    with pytest.raises(processor.DocumentProcessingError):
        processor.extract_text(tmp_path)




def test_rejects_real_pdf_without_readable_text(tmp_path):
    from pypdf import PdfWriter

    path = tmp_path / "empty.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with path.open("wb") as file:
        writer.write(file)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="No readable text"
    ):
        processor.extract_text(path)

# ZIP archive security regression tests

def _create_office_archive(path, extra_entries=None):
    import zipfile

    entries = {
        "[Content_Types].xml": "<Types></Types>",
        "word/document.xml": "<document></document>",
    }

    if extra_entries:
        entries.update(extra_entries)

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries.items():
            archive.writestr(name, content)


def test_rejects_malformed_zip_archive(tmp_path):
    path = tmp_path / "malformed.docx"
    path.write_bytes(b"This is not a ZIP archive.")

    with pytest.raises(
        processor.DocumentProcessingError,
        match="invalid or corrupted"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_missing_required_office_component(tmp_path):
    path = tmp_path / "missing.docx"

    import zipfile
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types></Types>")

    with pytest.raises(
        processor.DocumentProcessingError,
        match="Required Office document content is missing"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_duplicate_archive_entries(tmp_path):
    import zipfile

    path = tmp_path / "duplicate.docx"

    with pytest.warns(UserWarning):
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types></Types>")
            archive.writestr("word/document.xml", "<document></document>")
            archive.writestr("word/document.xml", "<duplicate></duplicate>")

    with pytest.raises(
        processor.DocumentProcessingError,
        match="duplicate archive entries"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_too_many_archive_entries(tmp_path, monkeypatch):
    path = tmp_path / "many_entries.docx"

    _create_office_archive(
        path,
        {"extra.xml": "extra"}
    )

    monkeypatch.setattr(processor, "MAX_ARCHIVE_ENTRIES", 2)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="too many archive entries"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_oversized_archive_component(tmp_path, monkeypatch):
    path = tmp_path / "large_component.docx"

    _create_office_archive(path)

    monkeypatch.setattr(processor, "MAX_ARCHIVE_ENTRY_SIZE", 5)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="component exceeds"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_excessive_total_expanded_size(tmp_path, monkeypatch):
    path = tmp_path / "large_archive.docx"

    _create_office_archive(path)

    monkeypatch.setattr(processor, "MAX_ARCHIVE_ENTRY_SIZE", 1000)
    monkeypatch.setattr(processor, "MAX_ARCHIVE_SIZE", 10)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="Expanded document size"
    ):
        processor._validate_zip_archive(path, "word/document.xml")


def test_rejects_excessive_compression_ratio(tmp_path, monkeypatch):
    path = tmp_path / "high_ratio.docx"

    _create_office_archive(
        path,
        {"word/extra.xml": "A" * 1000}
    )

    monkeypatch.setattr(processor, "MAX_COMPRESSION_RATIO", 1)

    with pytest.raises(
        processor.DocumentProcessingError,
        match="compression ratio"
    ):
        processor._validate_zip_archive(path, "word/document.xml")

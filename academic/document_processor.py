from pathlib import Path
from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from zipfile import ZipFile, BadZipFile

SUPPORTED_FORMATS = {
    ".pdf",
    ".docx",
    ".pptx"
}

MAX_EXTRACTED_CHARACTERS = 1_000_000
MAX_PDF_PAGES = 500

MAX_ARCHIVE_ENTRIES = 2000
MAX_ARCHIVE_SIZE = 64 * 1024 * 1024
MAX_ARCHIVE_ENTRY_SIZE = 32 * 1024 * 1024
MAX_COMPRESSION_RATIO = 1000


class DocumentProcessingError(Exception):
    pass


def _append_text(parts, value, current_length):
    """Append text without exceeding the extraction limit."""

    if not value:
        return current_length

    new_length = current_length + len(value)

    if new_length > MAX_EXTRACTED_CHARACTERS:
        raise DocumentProcessingError(
            "Extracted document text exceeds the allowed limit."
        )

    parts.append(value)
    return new_length


def _validate_zip_archive(path, required_file):
    """Validate DOCX/PPTX ZIP structure before parsing."""

    try:
        with ZipFile(path, "r") as archive:

            entries = archive.infolist()

            if len(entries) > MAX_ARCHIVE_ENTRIES:
                raise DocumentProcessingError(
                    "Document contains too many archive entries."
                )

            names = [entry.filename for entry in entries]

            if len(names) != len(set(names)):
                raise DocumentProcessingError(
                    "Document contains duplicate archive entries."
                )

            if "[Content_Types].xml" not in names:
                raise DocumentProcessingError(
                    "Invalid Office document structure."
                )

            if required_file not in names:
                raise DocumentProcessingError(
                    "Required Office document content is missing."
                )

            total_size = 0

            for entry in entries:

                if entry.flag_bits & 0x1:
                    raise DocumentProcessingError(
                        "Encrypted Office archives are not supported."
                    )

                if entry.file_size > MAX_ARCHIVE_ENTRY_SIZE:
                    raise DocumentProcessingError(
                        "An archive component exceeds the allowed size."
                    )

                total_size += entry.file_size

                if total_size > MAX_ARCHIVE_SIZE:
                    raise DocumentProcessingError(
                        "Expanded document size exceeds the allowed limit."
                    )

                if entry.file_size > 0 and entry.compress_size == 0:
                    raise DocumentProcessingError(
                        "Invalid archive compression metadata."
                    )

                if entry.compress_size > 0:
                    ratio = entry.file_size / entry.compress_size

                    if ratio > MAX_COMPRESSION_RATIO:
                        raise DocumentProcessingError(
                            "Document compression ratio exceeds the allowed limit."
                        )

            if archive.testzip() is not None:
                raise DocumentProcessingError(
                    "Document archive integrity validation failed."
                )

    except DocumentProcessingError:
        raise

    except (BadZipFile, OSError, RuntimeError, ValueError) as exc:
        raise DocumentProcessingError(
            "Document archive is invalid or corrupted."
        ) from exc


def extract_text(file_path):

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise DocumentProcessingError(
            "Document file does not exist."
        )

    extension = path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise DocumentProcessingError(
            "Unsupported document format."
        )

    try:

        if extension == ".pdf":
            text = extract_pdf(path)

        elif extension == ".docx":
            text = extract_docx(path)

        elif extension == ".pptx":
            text = extract_pptx(path)

        else:
            raise DocumentProcessingError(
                "Unsupported document format."
            )

    except DocumentProcessingError:
        raise

    except Exception as exc:
        raise DocumentProcessingError(
            "The document could not be processed."
        ) from exc

    text = text.strip()

    if not text:
        raise DocumentProcessingError(
            "No readable text was found in the document."
        )

    if len(text) > MAX_EXTRACTED_CHARACTERS:
        raise DocumentProcessingError(
            "Extracted document text exceeds the allowed limit."
        )

    return text


def extract_pdf(path):

    try:
        with open(path, "rb") as file:
            header = file.read(1024)

        if b"%PDF-" not in header:
            raise DocumentProcessingError(
                "File does not contain a valid PDF signature."
            )

        reader = PdfReader(str(path), strict=True)

        if reader.is_encrypted:
            raise DocumentProcessingError(
                "Password-protected PDFs are not supported."
            )

        if len(reader.pages) > MAX_PDF_PAGES:
            raise DocumentProcessingError(
                "PDF exceeds the maximum allowed page count."
            )

        parts = []
        current_length = 0

        for page_number, page in enumerate(reader.pages, start=1):

            page_text = page.extract_text() or ""

            if not page_text.strip():
                continue

            current_length = _append_text(
                parts,
                f"[PAGE {page_number}]\n",
                current_length
            )

            current_length = _append_text(
                parts,
                page_text,
                current_length
            )

            current_length = _append_text(
                parts,
                "\n\n",
                current_length
            )

        return "".join(parts)

    except DocumentProcessingError:
        raise

    except Exception as exc:
        raise DocumentProcessingError(
            "PDF validation or text extraction failed."
        ) from exc


def extract_docx(path):

    _validate_zip_archive(
        path,
        "word/document.xml"
    )

    document = Document(str(path))

    parts = []
    current_length = 0

    for paragraph in document.paragraphs:

        if paragraph.text.strip():

            current_length = _append_text(
                parts,
                paragraph.text + "\n",
                current_length
            )

    for table in document.tables:

        for row in table.rows:

            row_text = " | ".join(
                cell.text for cell in row.cells
            )

            current_length = _append_text(
                parts,
                row_text + "\n",
                current_length
            )

    return "".join(parts)


def extract_pptx(path):

    _validate_zip_archive(
        path,
        "ppt/presentation.xml"
    )

    presentation = Presentation(str(path))

    parts = []
    current_length = 0

    if len(presentation.slides) > MAX_PDF_PAGES:
        raise DocumentProcessingError(
            "Presentation exceeds the maximum allowed slide count."
        )

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        current_length = _append_text(
            parts,
            f"[SLIDE {slide_number}]\n",
            current_length
        )

        for shape in slide.shapes:

            if hasattr(shape, "text") and shape.text.strip():

                current_length = _append_text(
                    parts,
                    shape.text + "\n",
                    current_length
                )

        current_length = _append_text(
            parts,
            "\n",
            current_length
        )

    return "".join(parts)

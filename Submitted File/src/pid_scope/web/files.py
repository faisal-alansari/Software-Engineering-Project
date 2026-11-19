"""Where the website keeps files: one folder per session under DATA_DIR.

    DATA_DIR/sessions/<session id>/upload_<n>/original.pdf     the uploaded file
    DATA_DIR/sessions/<session id>/upload_<n>/page_<p>.png     page image the detector reads
    DATA_DIR/sessions/<session id>/upload_<n>/export_page_<p>/ annotated PDF + CSV files

Files are saved under our own names, never the user's file name, so a
crafted file name cannot write outside the folder.
"""

import shutil
from pathlib import Path

from PIL import Image

from pid_scope.core.prepare_image import IMAGE_SUFFIXES, UnsupportedFileError, load_pages

ALLOWED_SUFFIXES = IMAGE_SUFFIXES | {".pdf"}


class UploadError(ValueError):
    """The uploaded file is rejected; the message is shown to the user."""


def session_dir(data_dir: Path, session_id: str) -> Path:
    return data_dir / "sessions" / session_id


def upload_dir(data_dir: Path, session_id: str, upload_id: int) -> Path:
    return session_dir(data_dir, session_id) / f"upload_{upload_id}"


def check_upload(file_name: str, content: bytes, max_upload_mb: int) -> str:
    """Check type and size before anything is stored (FR-01). Returns the file suffix."""
    suffix = Path(file_name).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise UploadError("Only PDF, PNG and JPG files can be uploaded.")
    if not content:
        raise UploadError("The file is empty.")
    if len(content) > max_upload_mb * 1024 * 1024:
        raise UploadError(f"The file is larger than {max_upload_mb} MB.")
    return suffix


def save_upload(folder: Path, suffix: str, content: bytes, pdf_dpi: int, max_page_px: int,
                max_pages: int) -> tuple[Path, list[Path]]:
    """Save the file and one PNG per page. Rejects files that cannot be read.

    The pages are made now, not by the worker, so a broken file is rejected
    straight away with a clear message instead of failing later.
    """
    folder.mkdir(parents=True, exist_ok=True)
    original = folder / f"original{suffix}"
    original.write_bytes(content)
    try:
        pages = load_pages(original, pdf_dpi, max_page_px)
    except UnsupportedFileError as error:
        raise UploadError("The file could not be read. Is it a valid PDF or image?") from error
    except Image.DecompressionBombError as error:
        raise UploadError("The image is too large.") from error
    if not pages:
        raise UploadError("The PDF has no pages.")
    if len(pages) > max_pages:
        raise UploadError(f"The PDF has {len(pages)} pages; at most {max_pages} are allowed.")
    page_paths = []
    for number, page in enumerate(pages, start=1):
        path = folder / f"page_{number}.png"
        page.save(path)
        page_paths.append(path)
    return original, page_paths


def export_dir(page_image: Path, page_no: int) -> Path:
    return page_image.parent / f"export_page_{page_no}"


def remove_tree(folder: Path) -> None:
    shutil.rmtree(folder, ignore_errors=True)

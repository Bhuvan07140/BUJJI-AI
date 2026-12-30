
import os
import time
import uuid
import ctypes

from pathlib import Path
from datetime import datetime

import pymupdf
from docx import Document


HOME = Path.home()

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".txt", ".md",
    ".xlsx", ".pptx", ".csv",
    ".png", ".jpg", ".jpeg"
}

FILE_INDEX = {}


def get_roots():

    roots = {
        "downloads": HOME / "Downloads",
        "documents": HOME / "Documents",
        "desktop": HOME / "Desktop"
    }

    try:

        import winreg

        key_path = (
            r"Software\Microsoft\Windows"
            r"\CurrentVersion\Explorer\User Shell Folders"
        )

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path
        ) as key:

            names = {
                "downloads":
                    "{374DE290-123F-4565-9164-39C4925E467B}",
                "documents": "Personal",
                "desktop": "Desktop"
            }

            for name, value in names.items():

                try:

                    location, _ = winreg.QueryValueEx(
                        key, value
                    )

                    roots[name] = Path(
                        os.path.expandvars(location)
                    )

                except OSError:
                    pass

    except OSError:
        pass

    return roots


def register_file(path):

    path = path.resolve()

    for file_id, existing in FILE_INDEX.items():

        if existing == path:
            return file_id

    if len(FILE_INDEX) >= 500:
        FILE_INDEX.pop(next(iter(FILE_INDEX)))

    file_id = uuid.uuid4().hex[:12]

    FILE_INDEX[file_id] = path

    return file_id


def authorized_path(path):

    resolved = path.resolve()

    return any(
        resolved.is_relative_to(root.resolve())
        for root in get_roots().values()
    )


def resolve_file(file_id):

    path = FILE_INDEX.get(file_id)

    if path is None:
        raise ValueError("Unknown file ID.")

    if not path.is_file():
        raise FileNotFoundError("File no longer exists.")

    if not authorized_path(path):
        raise PermissionError("File outside approved folders.")

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise PermissionError("Unsupported file type.")

    return path


def find_files(
    query="",
    extension="",
    location="downloads",
    limit=10
):

    roots = get_roots()

    if location == "all":

        folders = list(roots.values())

    elif location in roots:

        folders = [roots[location]]

    else:

        return {
            "success": False,
            "error": "Unsupported search location."
        }

    extension = extension.lower().strip()

    if extension and not extension.startswith("."):
        extension = "." + extension

    if extension and extension not in ALLOWED_EXTENSIONS:

        return {
            "success": False,
            "error": "Unsupported file extension."
        }

    words = query.lower().split()

    limit = max(1, min(int(limit), 20))

    results = []
    visited = 0
    truncated = False

    deadline = time.monotonic() + 5

    for folder in folders:

        if not folder.exists():
            continue

        for root, dirs, files in os.walk(
            folder,
            followlinks=False
        ):

            dirs[:] = [
                d for d in dirs
                if not d.startswith(".")
                and d.lower() not in {
                    "node_modules",
                    "__pycache__",
                    ".venv",
                    ".git"
                }
            ]

            for filename in files:

                visited += 1

                if (
                    visited > 10000
                    or time.monotonic() > deadline
                ):
                    truncated = True
                    break

                path = Path(root) / filename

                suffix = path.suffix.lower()

                if suffix not in ALLOWED_EXTENSIONS:
                    continue

                if extension and suffix != extension:
                    continue

                if words and not all(
                    word in filename.lower()
                    for word in words
                ):
                    continue

                try:

                    if not authorized_path(path):
                        continue

                    stat = path.stat()

                    results.append({
                        "path": path,
                        "name": filename,
                        "modified": stat.st_mtime,
                        "created": stat.st_ctime,
                        "size_mb": round(
                            stat.st_size / 1024**2, 2
                        )
                    })

                except OSError:
                    continue

            if truncated:
                break

        if truncated:
            break

    results.sort(
        key=lambda item: item["modified"],
        reverse=True
    )

    output = []

    for item in results[:limit]:

        output.append({
            "file_id": register_file(item["path"]),
            "name": item["name"],
            "modified": datetime.fromtimestamp(
                item["modified"]
            ).isoformat(),
            "created": datetime.fromtimestamp(
                item["created"]
            ).isoformat(),
            "size_mb": item["size_mb"]
        })

    return {
        "success": True,
        "files": output,
        "matches_found": len(results),
        "search_truncated": truncated,
        "sorted_by": "last_modified"
    }


def open_file(file_id):

    path = resolve_file(file_id)

    os.startfile(str(path))

    return {
        "success": True,
        "file": path.name,
        "launch_requested": True,
        "window_verified": False
    }


def read_document(
    file_id,
    start_page=1,
    max_pages=5
):

    path = resolve_file(file_id)

    extension = path.suffix.lower()

    start_page = max(1, int(start_page))
    max_pages = max(1, min(int(max_pages), 10))

    if extension == ".pdf":

        pages = []
        remaining = 24000

        with pymupdf.open(path) as document:

            if document.needs_pass:

                return {
                    "success": False,
                    "error": "PDF is password protected."
                }

            total = len(document)

            if start_page > total:

                return {
                    "success": False,
                    "error": "Page number out of range."
                }

            end = min(
                total,
                start_page - 1 + max_pages
            )

            truncated_page = None

            for index in range(start_page - 1, end):

                text = document[index].get_text()

                if len(text) > remaining:

                    pages.append({
                        "page": index + 1,
                        "text": text[:remaining]
                    })

                    truncated_page = index + 1
                    break

                pages.append({
                    "page": index + 1,
                    "text": text
                })

                remaining -= len(text)

                if remaining <= 0:
                    break

            last_page = pages[-1]["page"] if pages else 0

            return {
                "success": True,
                "file": path.name,
                "total_pages": total,
                "pages": pages,
                "last_page_read": last_page,
                "truncated_page": truncated_page,
                "complete_document": (
                    start_page == 1
                    and last_page == total
                    and truncated_page is None
                ),
                "ocr_required": not any(
                    p["text"].strip()
                    for p in pages
                )
            }

    elif extension == ".docx":

        document = Document(path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        for table in document.tables:

            for row in table.rows:

                paragraphs.append(
                    " | ".join(
                        cell.text for cell in row.cells
                    )
                )

        text = "\n".join(paragraphs)

    elif extension in {".txt", ".md", ".csv"}:

        with path.open(
            "r",
            encoding="utf-8",
            errors="replace"
        ) as file:

            text = file.read(24001)

    else:

        return {
            "success": False,
            "error": "Reading this format is not implemented."
        }

    return {
        "success": True,
        "file": path.name,
        "text": text[:24000],
        "truncated": len(text) > 24000
    }

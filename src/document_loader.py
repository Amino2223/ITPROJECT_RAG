
import fitz  # PyMuPDF
from pathlib import Path
from docx import Document
import os
import warnings
from legacy_doc import extract_text


def load_pdf(file_path):
    """Đọc nội dung PDF, giữ riêng từng trang."""

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {pdf_path}")

    documents = []

    with fitz.open(pdf_path) as pdf_document:
        for page_number, page in enumerate(pdf_document, start=1):
            text = page.get_text("text")
            method = "native"
            if os.getenv("RAG_OCR", "0") == "1" and len("".join(text.split())) < 40:
                try:
                    tp = page.get_textpage_ocr(
                        language=os.getenv("RAG_OCR_LANG", "vie+eng"),
                        dpi=250, full=True,
                        tessdata=os.getenv("TESSDATA_PREFIX") or None
                    )
                    candidate = page.get_text("text", textpage=tp)
                    if len(candidate.strip()) > len(text.strip()):
                        text, method = candidate, "ocr"
                except Exception as exc:
                    raise RuntimeError(f"OCR failed: {pdf_path.name}, page {page_number}: {exc}") from exc

            documents.append({
                "page": page_number,
                "extraction_method": method,
                "text": text
            })

    return documents


def load_docx(file_path):
    """Đọc nội dung Word DOCX."""

    docx_path = Path(file_path)

    if not docx_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {docx_path}")

    word_document = Document(str(docx_path))

    contents = []

    # Đọc các đoạn văn
    for paragraph in word_document.paragraphs:
        if paragraph.text.strip():
            contents.append(paragraph.text)

    # Đọc nội dung bảng
    for table in word_document.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells
            )
            if row_text.strip():
                contents.append(row_text)

    text = "\n".join(contents)

    return [{
        "page": 1,
        "text": text
    }]


def load_doc(file_path):
    """Đọc nội dung Word DOC cũ."""

    doc_path = Path(file_path)

    if not doc_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {doc_path}")

    with open(doc_path, "rb") as file:
        result = extract_text(file.read())

    return [{
        "page": 1,
        "text": result.text
    }]


def load_txt(file_path):
    """Đọc nội dung file TXT."""

    txt_path = Path(file_path)

    if not txt_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {txt_path}")

    text = txt_path.read_text(
        encoding="utf-8-sig",
        errors="replace"
    )

    return [{
        "page": 1,
        "text": text
    }]


def load_document(file_path):
    """
    Tự nhận diện định dạng và gọi hàm đọc tương ứng.

    Hỗ trợ: PDF, DOC, DOCX, TXT.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {file_path}")

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    elif extension == ".docx":
        return load_docx(file_path)

    elif extension == ".doc":
        return load_doc(file_path)

    elif extension == ".txt":
        return load_txt(file_path)

    else:
        raise ValueError(
            f"Định dạng file không được hỗ trợ: {extension}"
        )
        
        

def load_documents(folder_path):
    """
    Đọc tất cả tài liệu được hỗ trợ trong một thư mục.

    Hỗ trợ: PDF, DOC, DOCX, TXT.
    """

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(
            f"Không tìm thấy thư mục: {folder}"
        )

    if not folder.is_dir():
        raise NotADirectoryError(
            f"Đường dẫn không phải thư mục: {folder}"
        )

    supported_extensions = {".pdf", ".doc", ".docx", ".txt"}

    all_documents = []

    for file_path in sorted(folder.iterdir()):

        # Bỏ qua thư mục con và file không hỗ trợ
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in supported_extensions:
            continue

        print(f"Đang đọc: {file_path.name}")

        documents = load_document(file_path)

        # Bổ sung thông tin nguồn tài liệu
        for document in documents:
            document["file_name"] = file_path.name
            document["file_type"] = file_path.suffix.lower()

        all_documents.extend(documents)

    return all_documents


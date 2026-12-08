
from pathlib import Path

from src.document import Document, ContentUnit
from src.document_loader import load_document


def load_as_document(file_path):
    """
    Đọc file bằng Loader cũ,
    sau đó chuyển kết quả sang cấu trúc Document mới.
    """

    path = Path(file_path)

    # Bước 1: Đọc file bằng Loader hiện tại
    raw_records = load_document(str(path))

    # Bước 2: Chuyển từng record thành ContentUnit
    content_units = []

    for record in raw_records:
        text = record.get("text", "")
        page_number = record.get("page")

        unit = ContentUnit(
            text=text,
            location_type="page" if path.suffix.lower() == ".pdf" else "section",
            location_number=page_number,
            metadata={"extraction_method": record.get("extraction_method", "native")}
        )

        content_units.append(unit)

    # Bước 3: Tạo Document chứa toàn bộ nội dung
    document = Document(
        document_id=path.stem,
        file_name=path.name,
        file_path=str(path.resolve()),
        file_type=path.suffix.lower(),
        content_units=content_units,
        metadata={
            "loader": "legacy_loader",
            "source_format": path.suffix.lower()
        }
    )

    return document

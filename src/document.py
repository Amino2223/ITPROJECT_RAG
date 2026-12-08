from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class ContentUnit:
    """
    Một đơn vị nội dung được trích xuất từ Document.
    Có thể là trang PDF, slide PPT hoặc một phần nội dung khác.
    """

    text: str

    location_type: str = "page"
    location_number: Optional[int] = None

    metadata: dict = field(default_factory=dict)


@dataclass
class Document:
    """
    Đại diện cho một tài liệu gốc trong Dataset.
    """

    document_id: str
    file_name: str
    file_path: str
    file_type: str

    content_units: list[ContentUnit] = field(default_factory=list)

    metadata: dict = field(default_factory=dict)

    @property
    def total_content_units(self):
        return len(self.content_units)

    @property
    def total_characters(self):
        return sum(
            len(unit.text)
            for unit in self.content_units
        )

    @property
    def full_text(self):
        return "\n\n".join(
            unit.text
            for unit in self.content_units
        )
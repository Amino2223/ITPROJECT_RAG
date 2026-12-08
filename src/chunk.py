
from dataclasses import dataclass, field


@dataclass
class Chunk:
    """
    Đại diện cho một đoạn văn bản nhỏ được tách từ Document.
    """

    chunk_id: str
    document_id: str
    text: str
    chunk_index: int

    metadata: dict = field(default_factory=dict)

    @property
    def total_characters(self):
        return len(self.text)

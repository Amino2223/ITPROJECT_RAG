from src.document_adapter import load_as_document

from src.text_splitter import split_text

from src.chunk import Chunk
from src.text_cleaner import clean_text

def document_to_chunks(
    file_path,
    chunk_size=500,
    chunk_overlap=50
):
    """
    Load file thành Document, sau đó chia ContentUnit thành các Chunk.
    Có thể tùy chỉnh Chunk Size và Chunk Overlap
    """
    # 1. Load file thành Document
    document = load_as_document(file_path)
    all_chunks = []
    chunk_index = 0
    # 2. Duyệt qua từng ContentUnit
    for content_unit in document.content_units:
        text = clean_text(content_unit.text)
        # Bỏ qua ContentUnit rỗng
        if not text or not text.strip():
            continue
        # 3. Chia text theo cấu hình được truyền vào
        text_chunks = split_text(
            text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        # 4. Tạo Chunk Object
        for chunk_text in text_chunks:
            chunk = Chunk(
                chunk_id=f"{document.document_id}_chunk_{chunk_index:04d}",
                document_id=document.document_id,
                text=chunk_text,
                chunk_index=chunk_index,
                metadata={
                    "source": document.file_name,
                    "page": content_unit.location_number or 1,
                    "extraction_method": content_unit.metadata.get("extraction_method", "native"),
                    "file_type": document.file_type,
                    "location_type": content_unit.location_type,
                    "location_number": content_unit.location_number,
                    "chunking_method": "recursive",
                    "chunk_size": chunk_size,
                    "chunk_overlap": chunk_overlap
                }
            )
            all_chunks.append(chunk)
            chunk_index += 1
    return document, all_chunks
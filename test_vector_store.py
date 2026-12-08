
from src.document_loader import load_pdf
from src.text_cleaner import clean_text
from src.text_splitter import split_text
from src.embedding import create_embeddings
from src.vector_store import save_to_chroma

PDF_PATH = "data/pdfs/sample.pdf"

# 1. Đọc PDF
documents = load_pdf(PDF_PATH)

# 2. Cleaning và Chunking
all_chunks = []

for document in documents:
    cleaned_text = clean_text(document["text"])
    chunks = split_text(cleaned_text)

    for chunk in chunks:
        all_chunks.append({
            "text": chunk,
            "metadata": {
                "source": "sample.pdf",
                "page": document["page"]
            }
        })

print("Tổng số Chunk:", len(all_chunks))

# 3. Tạo Embedding
texts = [chunk["text"] for chunk in all_chunks]
embeddings = create_embeddings(texts)

print("Đã tạo Embedding:", len(embeddings))

# 4. Lưu vào ChromaDB
collection = save_to_chroma(all_chunks, embeddings)

# 5. Kiểm tra dữ liệu
print("Tổng số dữ liệu trong ChromaDB:", collection.count())

# 6. Xem thử một dữ liệu
result = collection.get(
    ids=["chunk_0"],
    include=["documents", "metadatas"]
)

print("\nNội dung Chunk đầu tiên:")
print(result["documents"][0])

print("\nMetadata:")
print(result["metadatas"][0])

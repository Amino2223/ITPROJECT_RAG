
import chromadb

# Khởi tạo ChromaDB và lưu dữ liệu vào thư mục chroma_db
client = chromadb.PersistentClient(path="chroma_db")

# Tạo hoặc lấy Collection
collection = client.get_or_create_collection(
    name="pdf_knowledge_base",
    metadata={"hnsw:space": "cosine"}
)


def save_to_chroma(chunks, embeddings):
    # Kiểm tra số lượng Chunk và Embedding
    if len(chunks) != len(embeddings):
        raise ValueError("Số lượng Chunk và Embedding không khớp!")

    # Tạo ID cho từng Chunk
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    # Lấy nội dung văn bản
    documents = [chunk["text"] for chunk in chunks]

    # Lấy metadata
    metadatas = [chunk["metadata"] for chunk in chunks]

    # Lưu dữ liệu vào ChromaDB
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return collection


def search_similar_chunks(query_embedding, n_results=3):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    return results

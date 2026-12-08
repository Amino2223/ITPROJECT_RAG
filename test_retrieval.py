
from src.embedding import create_query_embedding
from src.vector_store import search_similar_chunks

# Câu hỏi thử nghiệm
question = "Sinh viên có mã số 22110056 là ai?"

# 1. Tạo Embedding cho câu hỏi
query_embedding = create_query_embedding(question)

print("Đã tạo Embedding cho câu hỏi!")
print("Số chiều:", len(query_embedding))

# 2. Tìm kiếm trong ChromaDB
results = search_similar_chunks(
    query_embedding,
    n_results=3
)

# 3. Hiển thị kết quả
print("\nCâu hỏi:", question)
print("\nKết quả tìm kiếm:")

for i in range(len(results["documents"][0])):
    print(f"\n--- Kết quả {i + 1} ---")
    print("Nội dung:", results["documents"][0][i])
    print("Metadata:", results["metadatas"][0][i])
    print("Distance:", results["distances"][0][i])

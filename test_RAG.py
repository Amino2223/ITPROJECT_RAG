
from src.embedding import create_query_embedding
from src.vector_store import search_similar_chunks
from src.generation import generate_answer
import time

# Câu hỏi người dùng
question = "embeding trong RAG là gì?"

# BƯỚC 1: Tạo Embedding cho câu hỏi
# Bước 1: Embedding câu hỏi
start = time.perf_counter()

query_embedding = create_query_embedding(question)

embedding_time = time.perf_counter() - start


# Bước 2: Tìm kiếm Chunk
start = time.perf_counter()

results = search_similar_chunks(
    query_embedding,
    n_results=3
)

retrieval_time = time.perf_counter() - start


# Bước 3: Chuẩn bị dữ liệu cho Generation
retrieved_chunks = []

for i in range(len(results["documents"][0])):
    retrieved_chunks.append({
        "text": results["documents"][0][i],
        "page": results["metadatas"][0][i]["page"]
    })


# Bước 4: Generation
start = time.perf_counter()

try:
    answer = generate_answer(question, retrieved_chunks)
    print("\nCÂU TRẢ LỜI:")
    print(answer)

except Exception as error:
    answer = None
    print("\nKhông thể tạo câu trả lời:", error)

finally:
    generation_time = time.perf_counter() - start

print("\n===== THỜI GIAN XỬ LÝ =====")
print(f"Embedding:  {embedding_time:.2f} giây")
print(f"Retrieval:  {retrieval_time:.2f} giây")
print(f"Generation: {generation_time:.2f} giây")
print(f"Tổng thời gian: {embedding_time + retrieval_time + generation_time:.2f} giây")

# BƯỚC 3: Chuẩn bị Context
retrieved_chunks = []

for i in range(len(results["documents"][0])):
    retrieved_chunks.append({
        "text": results["documents"][0][i],
        "page": results["metadatas"][0][i]["page"]
    })

# BƯỚC 4: Generation - Tạo câu trả lời
answer = generate_answer(
    question,
    retrieved_chunks
)

# BƯỚC 5: Hiển thị kết quả
# print("\nCÂU HỎI:")
#print(question)

#print("\nCÂU TRẢ LỜI:")
#print(answer)


from src.document_loader import load_pdf
from src.text_cleaner import clean_text
from src.text_splitter import split_text
from src.embedding import create_embeddings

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

# 3. Lấy nội dung của các Chunk
texts = [chunk["text"] for chunk in all_chunks]

# 4. Tạo Embedding
embeddings = create_embeddings(texts)

# 5. Kiểm tra kết quả
print("Tổng số Embedding:", len(embeddings))
print("Số chiều mỗi vector:", len(embeddings[0]))
print("5 giá trị đầu tiên:", embeddings[0][:5])

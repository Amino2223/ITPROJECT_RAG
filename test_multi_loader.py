
from src.document_loader import load_documents

# Đọc toàn bộ tài liệu trong thư mục
documents = load_documents("data/pdfs")

print("\n========== KẾT QUẢ ==========")

print("Tổng số phần nội dung:", len(documents))

for document in documents:
    print("\n----------------------------")
    print("Tên file:", document["file_name"])
    print("Loại file:", document["file_type"])
    print("Trang:", document["page"])
    print("Nội dung:")
    print(document["text"][:300])

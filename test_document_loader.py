
from src.document_loader import load_document

file_path = "data/pdfs/Tong_Hop_Kien_Thuc_Web_Security.docx"

documents = load_document(file_path)

print("Số phần nội dung:", len(documents))

for document in documents:
    print("\nTrang:", document["page"])
    print(document["text"][:1000])

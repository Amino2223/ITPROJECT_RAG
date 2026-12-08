
from src.document_adapter import load_as_document

# Test 1: PDF
pdf_path = "data/pdfs/sample.pdf"

# Test 2: TXT
txt_path = "data/pdfs/01_tong_quan_va_do_phuc_tap_thuat_toan.txt"

test_files = [pdf_path, txt_path]

for file_path in test_files:

    document = load_as_document(file_path)

    print("\n" + "=" * 60)
    print("FILE:", document.file_name)
    print("=" * 60)

    print("Document ID:", document.document_id)
    print("File type:", document.file_type)
    print("Số Content Units:", document.total_content_units)
    print("Tổng ký tự:", document.total_characters)

    print("\nMetadata:")
    print(document.metadata)

    print("\nNội dung mẫu:")
    for unit in document.content_units[:2]:
        print(f"Location: {unit.location_type} {unit.location_number}")
        print(unit.text[:300])
        print("-" * 30)

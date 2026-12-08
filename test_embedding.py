
from src.embedding import create_embedding

# Văn bản kiểm tra
text = "Artificial Intelligence helps computers understand human language."

# Tạo vector
vector = create_embedding(text)

# Hiển thị kết quả
print("Embedding thành công!")
print("Số chiều vector:", len(vector))
print("5 giá trị đầu tiên:", vector[:5])

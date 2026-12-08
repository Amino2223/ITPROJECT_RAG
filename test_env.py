
import os
from dotenv import load_dotenv

# Đọc dữ liệu từ file .env
load_dotenv()

# Lấy API Key
api_key = os.getenv("GEMINI_API_KEY")

# Kiểm tra API Key
if api_key:
    print("Gemini API Key đã được đọc thành công!")
else:
    print("Không tìm thấy Gemini API Key!")


import re


def clean_text(text):
    # Thay nhiều khoảng trắng liên tiếp bằng một dấu cách
    text = re.sub(r"[ \t]+", " ", text)

    # Loại bỏ các dòng trống liên tiếp
    text = re.sub(r"\n\s*\n+", "\n", text)

    # Xóa khoảng trắng ở đầu và cuối văn bản
    text = text.strip()

    return text


import os
import time
import re
from google.genai import errors
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Đọc API Key từ file .env
load_dotenv()

# Lấy API Key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Không tìm thấy GEMINI_API_KEY trong file .env")

# Khởi tạo Gemini Client
client = genai.Client(api_key=api_key)

# Chọn model Embedding
EMBEDDING_MODEL = "gemini-embedding-001"


# Pace by number of texts, conservatively treating each text as one quota unit.
_next_request = 0.0

def _embed_with_retry(**kwargs):
    global _next_request
    contents = kwargs["contents"]
    units = 1 if isinstance(contents, str) else len(contents)
    for attempt in range(5):
        delay = _next_request - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        _next_request = time.monotonic() + max(1, units) * 1.0
        try:
            return client.models.embed_content(**kwargs)
        except errors.APIError as exc:
            if exc.code != 429 or attempt == 4:
                raise
            match = re.search(r"retry in ([0-9.]+)s", str(exc), re.I)
            wait = max(65.0, float(match.group(1)) + 2 if match else 0)
            print(f"[Gemini] 429: retry {attempt+1}/4 in {wait:.0f}s", flush=True)
            time.sleep(wait)

def create_embedding(text):
    # Kiểm tra văn bản đầu vào
    if not text or not text.strip():
        raise ValueError("Văn bản đầu vào không được để trống")

    # Gửi văn bản đến Gemini để tạo Embedding
    response = _embed_with_retry(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    # Lấy danh sách giá trị vector
    embedding = response.embeddings[0].values

    return embedding



def create_embeddings(texts):
    # Kiểm tra danh sách văn bản
    if not texts:
        raise ValueError("Danh sách văn bản không được để trống")

    # Gửi nhiều văn bản đến Gemini cùng lúc
    response = _embed_with_retry(
        model=EMBEDDING_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    # Lấy danh sách vector
    embeddings = [
        item.values for item in response.embeddings
    ]

    return embeddings



def create_query_embedding(question):
    # Kiểm tra câu hỏi
    if not question or not question.strip():
        raise ValueError("Câu hỏi không được để trống")

    # Tạo Embedding cho câu hỏi
    response = _embed_with_retry(
        model=EMBEDDING_MODEL,
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    # Lấy vector
    embedding = response.embeddings[0].values

    return embedding

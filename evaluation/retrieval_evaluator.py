import json
import csv
import sys
from pathlib import Path
from datetime import datetime


# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Cho phép import module từ thư mục src
sys.path.insert(0, str(BASE_DIR))

DATASET_PATH = BASE_DIR / "evaluation" / "test_dataset_template.json"

RESULT_DIR = BASE_DIR / "evaluation" / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

RESULT_CSV = RESULT_DIR / "retrieval_evaluation_results.csv"

TOP_K = 5


# =========================================================
# IMPORT EXISTING RAG MODULES
# =========================================================

from src.embedding import create_query_embedding
from src.vector_store import search_similar_chunks


# =========================================================
# LOAD DATASET
# =========================================================

def load_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy dataset: {DATASET_PATH}"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if isinstance(dataset, list):
        questions = dataset

    elif isinstance(dataset, dict):
        questions = dataset.get(
            "questions",
            dataset.get("data", [])
        )

    else:
        raise ValueError("Dataset không đúng định dạng.")

    print(f"Đã tải {len(questions)} câu hỏi.")

    return questions


# =========================================================
# VALIDATE DATASET
# =========================================================

def validate_dataset(dataset):

    required_fields = [
        "question_id",
        "question",
        "source_file"
    ]

    valid_questions = []

    for item in dataset:

        missing_fields = [
            field for field in required_fields
            if field not in item
        ]

        if missing_fields:

            print(
                f"Bỏ qua {item.get('question_id', 'UNKNOWN')}: "
                f"Thiếu {missing_fields}"
            )

        else:

            valid_questions.append(item)

    print(f"Câu hỏi hợp lệ: {len(valid_questions)}")

    return valid_questions


# =========================================================
# RETRIEVAL
# =========================================================

def retrieve(question, top_k=5):

    # 1. Tạo embedding cho câu hỏi
    query_embedding = create_query_embedding(question)

    # 2. Tìm kiếm trong ChromaDB
    search_results = search_similar_chunks(
        query_embedding,
        n_results=top_k
    )

    # 3. Lấy dữ liệu từ kết quả ChromaDB
    documents = search_results.get("documents", [[]])[0]

    metadatas = search_results.get("metadatas", [[]])[0]

    distances = search_results.get("distances", [[]])[0]

    retrieved_results = []

    # 4. Ghép document, metadata và distance
    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        metadata = metadata or {}

        retrieved_results.append({
            "text": document,
            "source": metadata.get(
                "source",
                metadata.get("file_name", "unknown")
            ),
            "page": metadata.get("page"),
            "location_number": metadata.get("location_number"),
            "distance": distance,
            "metadata": metadata
        })

    return retrieved_results


# =========================================================
# SOURCE MATCHING
# =========================================================

def normalize_source(source):

    return Path(str(source)).name.strip().lower()


def is_source_match(retrieved_source, expected_source):

    retrieved_source = normalize_source(retrieved_source)

    expected_source = normalize_source(expected_source)

    return retrieved_source == expected_source


# =========================================================
# HIT@K
# =========================================================

def calculate_hit_at_k(retrieved_results, expected_source, k):

    top_k_results = retrieved_results[:k]

    for result in top_k_results:

        if is_source_match(
            result.get("source", ""),
            expected_source
        ):

            return 1

    return 0


# =========================================================
# EVALUATE ONE QUESTION
# =========================================================

def evaluate_question(item):

    question_id = item.get("question_id", "")

    question = item.get("question", "")

    expected_source = item.get("source_file", "")

    processing_status = item.get(
        "processing_status",
        "unknown"
    )

    # Các tài liệu hiện chưa xử lý được trong pipeline
    if processing_status in [
        "needs_ocr",
        "unsupported_ppt"
    ]:

        return {
            "question_id": question_id,
            "question": question,
            "expected_source": expected_source,
            "processing_status": processing_status,
            "retrieved_sources": "",
            "retrieved_distances": "",
            "hit_at_1": "",
            "hit_at_3": "",
            "hit_at_5": "",
            "status": "SKIPPED",
            "error": ""
        }

    try:

        # Thực hiện Retrieval
        retrieved_results = retrieve(
            question,
            top_k=TOP_K
        )

        retrieved_sources = [
            result["source"]
            for result in retrieved_results
        ]

        retrieved_distances = [
            result["distance"]
            for result in retrieved_results
        ]

        # Tính Hit@K
        hit1 = calculate_hit_at_k(
            retrieved_results,
            expected_source,
            1
        )

        hit3 = calculate_hit_at_k(
            retrieved_results,
            expected_source,
            3
        )

        hit5 = calculate_hit_at_k(
            retrieved_results,
            expected_source,
            5
        )

        return {
            "question_id": question_id,
            "question": question,
            "expected_source": expected_source,
            "processing_status": processing_status,
            "retrieved_sources": " | ".join(
                retrieved_sources
            ),
            "retrieved_distances": " | ".join(
                str(distance)
                for distance in retrieved_distances
            ),
            "hit_at_1": hit1,
            "hit_at_3": hit3,
            "hit_at_5": hit5,
            "status": "SUCCESS",
            "error": ""
        }

    except Exception as error:

        return {
            "question_id": question_id,
            "question": question,
            "expected_source": expected_source,
            "processing_status": processing_status,
            "retrieved_sources": "",
            "retrieved_distances": "",
            "hit_at_1": "",
            "hit_at_3": "",
            "hit_at_5": "",
            "status": "ERROR",
            "error": str(error)
        }


# =========================================================
# EVALUATE DATASET
# =========================================================

def evaluate_dataset(dataset):

    results = []

    total = len(dataset)

    print("\n========== RUNNING RETRIEVAL EVALUATION ==========\n")

    for index, item in enumerate(dataset, start=1):

        print(f"[{index}/{total}] {item['question_id']}")

        print(f"Question: {item['question']}")

        result = evaluate_question(item)

        results.append(result)

        print(f"Status: {result['status']}")

        if result["status"] == "SUCCESS":

            print(f"Hit@1: {result['hit_at_1']}")

            print(f"Hit@3: {result['hit_at_3']}")

            print(f"Hit@5: {result['hit_at_5']}")

            print("Retrieved sources:")

            for source in result["retrieved_sources"].split(" | "):

                print(f"  - {source}")

        elif result["status"] == "SKIPPED":

            print(
                "Skipped due to processing status:",
                result["processing_status"]
            )

        else:

            print("Error:", result["error"])

        print("-" * 60)

    return results


# =========================================================
# SAVE CSV
# =========================================================

def save_results(results):

    if not results:

        print("Không có kết quả để lưu.")

        return

    fieldnames = list(results[0].keys())

    with open(
        RESULT_CSV,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

    print("\nĐã lưu CSV tại:")

    print(RESULT_CSV)


# =========================================================
# SUMMARY
# =========================================================

def calculate_summary(results):

    successful_results = [
        result
        for result in results
        if result["status"] == "SUCCESS"
    ]

    skipped_results = [
        result
        for result in results
        if result["status"] == "SKIPPED"
    ]

    error_results = [
        result
        for result in results
        if result["status"] == "ERROR"
    ]

    total = len(successful_results)

    print("\n" + "=" * 60)

    print("RETRIEVAL EVALUATION SUMMARY")

    print("=" * 60)

    print(f"Tổng số câu hỏi: {len(results)}")

    print(f"Đánh giá thành công: {total}")

    print(f"Bỏ qua: {len(skipped_results)}")

    print(f"Lỗi: {len(error_results)}")

    if total == 0:

        print("Không có câu hỏi hợp lệ để tính metric.")

        return

    for k in [1, 3, 5]:

        metric_name = f"hit_at_{k}"

        hit_count = sum(
            result[metric_name]
            for result in successful_results
        )

        score = hit_count / total

        print(
            f"Hit@{k}: {hit_count}/{total} "
            f"({score:.2%})"
        )

    print("=" * 60)


# =========================================================
# MAIN
# =========================================================

def main():

    print("=" * 60)

    print("RAG RETRIEVAL EVALUATION")

    print("=" * 60)

    # Load dataset
    dataset = load_dataset()

    # Validate
    dataset = validate_dataset(dataset)

    # Run evaluation
    results = evaluate_dataset(dataset)

    # Save results
    save_results(results)

    # Summary
    calculate_summary(results)

    print("\nEvaluation completed.")

    print(
        "Execution time:",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )


if __name__ == "__main__":

    main()
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database import connect

THRESHOLD = 0.32


@lru_cache(maxsize=2)
def lapbang(texts):
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    return vectorizer, vectorizer.fit_transform(texts)


def find_faq(question, rows):
    question = question.strip()
    if not question or not rows:
        return None, None

    texts = tuple(f"{row['question']} {row['answer']}" for row in rows)
    vectorizer, faq_vectors = lapbang(texts)
    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(question_vector, faq_vectors)[0]
    best_index = int(scores.argmax())
    best_score = float(scores[best_index])

    if best_score < THRESHOLD:
        return None, best_score

    return rows[best_index], best_score


def main():
    with connect() as db:
        rows = db.execute("""
            SELECT id, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

    print(f"Đã đọc {len(rows)} FAQ từ SQLite.")
    if not rows:
        return

    while True:
        question = input("\nNhập câu hỏi (Enter để thoát): ").strip()
        if not question:
            break

        row, score = find_faq(question, rows)
        print(f"Điểm tương đồng: {score:.3f}")

        if row is None:
            print("Chưa tìm thấy FAQ phù hợp.")
        else:
            print("FAQ tìm được:", row["question"])
            print("Trả lời:", row["answer"])
            print("Nguồn:", row["source_url"])


if __name__ == "__main__":
    main()
import pandas as pd

from database import DATA_DIR, connect, init_db

COLUMNS = ["topic", "question", "answer", "source_url"]


def main():
    init_db()

    raw = pd.read_csv(
        DATA_DIR / "faq_raw.csv",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )

    missing = [col for col in COLUMNS if col not in raw.columns]
    if missing:
        raise ValueError(f"File CSV thiếu cột: {', '.join(missing)}")

    clean = raw[COLUMNS].copy()
    for col in COLUMNS:
        clean[col] = (
            clean[col]
            .str.normalize("NFC")
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    clean = clean[clean.ne("").all(axis=1)]
    clean = clean[clean["source_url"].str.startswith("https://")]
    clean = clean.drop_duplicates(subset=["question"], keep="first")

    with connect() as db:
        before = db.total_changes
        db.executemany("""
            INSERT INTO faq (topic, question, answer, source_url)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(question) DO NOTHING
        """, clean.itertuples(index=False, name=None))
        added = db.total_changes - before

        total = db.execute("SELECT COUNT(*) FROM faq").fetchone()[0]

    print(f"Số dòng đọc từ CSV: {len(raw)}")
    print(f"Số dòng còn lại sau làm sạch: {len(clean)}")
    print(f"Số FAQ mới được thêm: {added}")
    print(f"Tổng số FAQ trong SQLite: {total}")


if __name__ == "__main__":
    main()
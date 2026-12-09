from contextlib import closing

from common import PRIVATE_ID, QUESTION, embed, open_postgres, open_tuesday, terms, vector_literal

LAB_NOTICE = (
    f"[가상] AI 실습실 공지 | {QUESTION} "
    "실습실에서 사용한 식용유는 식힌 뒤 밀폐 용기에 담아 준비실 A의 녹색 전용수거함에 넣어요."
)

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS ai15_thu;
CREATE TABLE IF NOT EXISTS ai15_thu.documents (
    id text PRIMARY KEY,
    title text NOT NULL,
    audience text NOT NULL CHECK (audience IN ('public', 'instructor'))
);
CREATE TABLE IF NOT EXISTS ai15_thu.chunks (
    id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES ai15_thu.documents(id),
    body text NOT NULL,
    pages text NOT NULL,
    terms text[] NOT NULL,
    embedding vector(384) NOT NULL
);
"""


def main():
    with closing(open_tuesday()) as sqlite:
        public_rows = sqlite.execute("SELECT id, text, pages, vector FROM chunks ORDER BY id").fetchall()
    if len(public_rows) != 43 or any(len(blob) != 384 * 4 for _, _, _, blob in public_rows):
        raise SystemExit("화요일 02_store.py로 만든 43개·384차원 SQLite가 필요합니다.")

    private_vector, = embed([f"passage: {LAB_NOTICE}"])
    rows = [(key, "pdf", body, pages, terms(body), vector_literal(blob))
            for key, body, pages, blob in public_rows]
    rows.append((PRIVATE_ID, "lab", LAB_NOTICE, "", terms(LAB_NOTICE), vector_literal(private_vector)))

    with open_postgres() as db:
        db.execute(SCHEMA)
        # 이 수업의 전용 스키마만 한 트랜잭션에서 다시 채웁니다.
        db.execute("TRUNCATE ai15_thu.chunks, ai15_thu.documents")
        with db.cursor() as cursor:
            cursor.executemany("INSERT INTO ai15_thu.documents VALUES (%s, %s, %s)", [
                ("pdf", "분리수거대상 재활용가능자원의 품목 및 분리배출요령", "public"),
                ("lab", "[가상] AI 실습실 공지", "instructor"),
            ])
            cursor.executemany("INSERT INTO ai15_thu.chunks VALUES (%s, %s, %s, %s, %s, %s::vector)", rows)
        status = db.execute("""
            SELECT version() AS engine, (SELECT extversion FROM pg_extension WHERE extname = 'vector') AS vector
        """).fetchone()
    print(f"{status['engine']} | pgvector {status['vector']}")
    print("공개 PDF 43개 + 가상 강사 문서 1개 | E5 384차원")


if __name__ == "__main__":
    main()

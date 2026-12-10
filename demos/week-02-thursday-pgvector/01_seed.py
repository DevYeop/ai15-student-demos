from argparse import ArgumentParser
from contextlib import closing

from common import (
    GUIDE_ANSWER, GUIDE_ID, SALARY_TITLE, embed, load_salary_rows, open_postgres, open_tuesday,
    salary_line, terms, vector_literal,
)

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS ai15_thu;
CREATE TABLE IF NOT EXISTS ai15_thu.documents (
    id text PRIMARY KEY,
    title text NOT NULL,
    audience text NOT NULL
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


def seed(*, include_pdf=False):
    # 문서마다 권한 한 값만 저장하고, 각 청크는 문서 ID를 가리킵니다.
    documents = [("guide", "일반 인사 안내", "public"), ("salary", SALARY_TITLE, "hr")]
    rows = []
    if include_pdf:
        with closing(open_tuesday()) as sqlite:
            public_rows = sqlite.execute("SELECT id, text, pages, vector FROM chunks ORDER BY id").fetchall()
        if len(public_rows) != 43 or any(len(blob) != 384 * 4 for _, _, _, blob in public_rows):
            raise SystemExit("화요일 02_store.py로 만든 43개·384차원 SQLite가 필요합니다.")
        documents.append(("pdf", "공개 PDF", "public"))
        rows.extend((key, "pdf", body, pages, terms(body), vector_literal(blob))
                    for key, body, pages, blob in public_rows)

    hr_chunks = [(GUIDE_ID, "guide", GUIDE_ANSWER)]
    hr_chunks.extend((f"salary:{step}", "salary", salary_line(step, base))
                     for step, base in load_salary_rows())
    hr_vectors = embed([f"passage: {body}" for _, _, body in hr_chunks])
    rows.extend((key, document, body, "", terms(body), vector_literal(vector))
                for (key, document, body), vector in zip(hr_chunks, hr_vectors, strict=True))

    with open_postgres() as db:
        db.execute(SCHEMA)
        # 이 수업의 전용 스키마만 한 트랜잭션에서 다시 채웁니다.
        db.execute("TRUNCATE ai15_thu.chunks, ai15_thu.documents")
        db.execute("ALTER TABLE ai15_thu.documents DROP CONSTRAINT IF EXISTS documents_audience_check")
        db.execute("ALTER TABLE ai15_thu.documents ADD CHECK (audience IN ('public', 'hr'))")
        with db.cursor() as cursor:
            cursor.executemany("INSERT INTO ai15_thu.documents VALUES (%s, %s, %s)", documents)
            cursor.executemany("INSERT INTO ai15_thu.chunks VALUES (%s, %s, %s, %s, %s, %s::vector)", rows)
        status = db.execute("""
            SELECT version() AS engine, (SELECT extversion FROM pg_extension WHERE extname = 'vector') AS vector
        """).fetchone()
    print(f"{status['engine']} | pgvector {status['vector']}")
    print(f"문서 {len(documents)}개 · 청크 {len(rows)}개 저장")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--include-pdf", action="store_true", help="별도 DB 비교용 화요일 데이터도 넣습니다.")
    seed(include_pdf=parser.parse_args().include_pdf)

"""같은 벡터의 거리 결과를 SQLite+sqlite-vec와 pgvector에서 검산합니다."""

from contextlib import closing

from common import QUESTION, embed, open_postgres, open_tuesday, vector_literal

PG_SEARCH = """
SELECT id, embedding <=> %s::vector AS distance
FROM ai15_thu.chunks
WHERE document_id = 'pdf'
ORDER BY distance, id
LIMIT 3
"""


def main():
    query, = embed([f"query: {QUESTION}"])
    with closing(open_tuesday()) as sqlite:
        sqlite_rows = sqlite.execute("""
            SELECT id, vec_distance_cosine(vector, ?) AS distance
            FROM chunks ORDER BY distance, id LIMIT 3
        """, (query,)).fetchall()
    with open_postgres() as db:
        pg_rows = db.execute(PG_SEARCH, (vector_literal(query),)).fetchall()

    print(QUESTION)
    print("SQLite + sqlite-vec               PostgreSQL + pgvector")
    for (key, distance), pg in zip(sqlite_rows, pg_rows, strict=True):
        print(f"{key:10} {distance:.6f}               {pg['id']:10} {pg['distance']:.6f}")
        assert key == pg["id"] and abs(distance - pg["distance"]) < 1e-5
    assert len(pg_rows) == 3
    print("같은 공개 청크 43개와 같은 E5 벡터로 계산한 상위 3개가 일치합니다.")


if __name__ == "__main__":
    main()

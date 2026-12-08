import sqlite3

import sqlite_vec

from models import embed

QUESTION = "다 마신 우유팩은 전용 통이 안 보이면 어디에 버려요?"


def search(question):
    # 문서와 같은 E5를 쓰되 질문에는 query:를 붙입니다.
    vector = embed([f"query: {question}"])[0]
    with sqlite3.connect("file:basics-vectors.sqlite3?mode=ro", uri=True) as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        # 코사인 거리는 작을수록 가까워서, 가장 작은 3개를 고릅니다.
        return db.execute(
            "SELECT id, text, pages, vec_distance_cosine(vector, ?) AS distance "
            "FROM chunks ORDER BY distance, id LIMIT 3", (vector,)
        ).fetchall()


if __name__ == "__main__":
    print(f"질문: {QUESTION}")
    for chunk_id, text, pages, distance in search(QUESTION):
        print(f"{chunk_id} · PDF {pages}쪽 · 거리 {distance:.3f}\n{text[:100]}")

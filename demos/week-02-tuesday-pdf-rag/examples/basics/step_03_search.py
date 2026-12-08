import sqlite3

import sqlite_vec

from models import embed

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
TOP_K = 3  # 1이나 5로 바꿔 몇 개의 청크가 나오는지 비교합니다.


def search(question, k=TOP_K):
    # 문서와 같은 E5를 쓰되 질문에는 query:를 붙입니다.
    vector = embed([f"query: {question}"])[0]
    with sqlite3.connect("file:basics-vectors.sqlite3?mode=ro", uri=True) as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        # 코사인 거리가 작은 청크부터 k개를 고릅니다.
        return db.execute(
            "SELECT id, text, pages, vec_distance_cosine(vector, ?) AS distance "
            "FROM chunks ORDER BY distance, id LIMIT ?", (vector, k)
        ).fetchall()


if __name__ == "__main__":
    print(f"질문: {QUESTION}")
    matches = search(QUESTION, TOP_K)
    for rank, (chunk_id, text, pages, distance) in enumerate(matches, start=1):
        print(f"\n{rank}위 · {chunk_id} · PDF {pages}쪽 · 거리 {distance:.3f}")
        print(text)  # 답에 쓸 근거가 있는지 청크의 원문을 읽어 봅니다.

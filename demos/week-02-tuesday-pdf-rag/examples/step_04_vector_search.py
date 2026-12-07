import sqlite3

import sqlite_vec

from examples.step_03_bm25 import QUESTION
from models import embed
from read_pdf import read_chunks


def vector_search(chunks, question):
    # E5는 문서에 passage:, 검색어에 query:를 붙여 벡터로 바꿉니다.
    passages = [f"passage: {chunk['text']}" for chunk in chunks.values()]
    vectors = embed(passages + [f"query: {question}"])
    document_vectors, query_vector = vectors[:-1], vectors[-1]

    # 실습이 끝나면 사라지는 SQLite에 문서 벡터를 넣습니다.
    with sqlite3.connect(":memory:") as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        db.execute("CREATE TABLE chunks (id TEXT PRIMARY KEY, vector BLOB)")
        db.executemany("INSERT INTO chunks VALUES (?, ?)", zip(chunks, document_vectors))

        # 코사인 거리는 1 - 코사인 유사도입니다. 가까운 청크부터 보려고 작은 값부터 나열합니다.
        return db.execute(
            "SELECT id, vec_distance_cosine(vector, ?) AS distance FROM chunks ORDER BY distance, rowid",
            (query_vector,),
        ).fetchall()


if __name__ == "__main__":
    question = QUESTION
    print(f"질문 · {question}", flush=True)
    for rank, (chunk_id, distance) in enumerate(vector_search(read_chunks(), question)[:3], start=1):
        print(f"{rank}위 · 청크 {chunk_id} · 코사인 거리 {distance:.3f}")

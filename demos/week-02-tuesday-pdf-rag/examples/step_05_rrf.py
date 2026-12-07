from collections import defaultdict

from examples.step_03_bm25 import QUESTION, keyword_search
from examples.step_04_vector_search import vector_search
from read_pdf import read_chunks

RRF_K = 60


def fuse_ranks(keyword_ids, vector_ids):
    scores = defaultdict(float)
    for ranking in (keyword_ids, vector_ids):
        for rank, chunk_id in enumerate(ranking, start=1):
            # 같은 청크가 두 목록에 있으면 각각의 순위 점수가 더해집니다.
            scores[chunk_id] += 1 / (RRF_K + rank)
    return scores


def hybrid_search(chunks, question):
    keyword_ids = [chunk_id for chunk_id, _ in keyword_search(chunks, question)]
    vector_ids = [chunk_id for chunk_id, _ in vector_search(chunks, question)]
    scores = fuse_ranks(keyword_ids, vector_ids)
    ranked_ids = sorted(chunks, key=lambda chunk_id: -scores[chunk_id])
    return keyword_ids, vector_ids, ranked_ids, scores


if __name__ == "__main__":
    print(f"질문 · {QUESTION}", flush=True)
    keyword_ids, vector_ids, hybrid_ids, scores = hybrid_search(read_chunks(), QUESTION)
    print("BM25 상위 3개 ·", keyword_ids[:3])
    print("E5 상위 3개 ·", vector_ids[:3])
    for rank, chunk_id in enumerate(hybrid_ids[:8], start=1):
        print(f"혼합 {rank}위 · 청크 {chunk_id} · RRF {scores[chunk_id]:.6f}")

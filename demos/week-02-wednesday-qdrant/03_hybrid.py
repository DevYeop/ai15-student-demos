"""BM25 순위와 Qdrant 벡터 순위를 합쳐 후보 8개를 고릅니다."""

from collections import defaultdict

from rank_bm25 import BM25Okapi

from recycling import QUESTION, load_rows, open_collection, query_points, query_vector
from read_pdf import bigrams

RRF_K = 60
CANDIDATES = 8


def bm25_ranking(rows):
    bm25 = BM25Okapi([bigrams(text) for _, text, _, _ in rows])
    scores = bm25.get_scores(bigrams(QUESTION))
    ids = [chunk_id for chunk_id, _, _, _ in rows]
    pairs = sorted(zip(ids, scores), key=lambda pair: -pair[1])
    return [chunk_id for chunk_id, score in pairs if score > 0]


def fuse(bm25_rank, vector_rank):
    scores = defaultdict(float)
    for ranking in (bm25_rank, vector_rank):
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] += 1 / (RRF_K + rank)
    ordered = sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))
    return ordered[:CANDIDATES]


def main():
    rows = load_rows()
    client = open_collection(rows)
    hits = query_points(client, query_vector(), limit=len(rows))
    vector_rank = [hit.payload["chunk_id"] for hit in hits]
    bm25_rank = bm25_ranking(rows)
    candidates = fuse(bm25_rank, vector_rank)
    bm25_position = {chunk_id: rank for rank, chunk_id in enumerate(bm25_rank, 1)}
    vector_position = {chunk_id: rank for rank, chunk_id in enumerate(vector_rank, 1)}
    print(QUESTION)
    print(f"BM25 {len(bm25_rank)}개 · 벡터 {len(vector_rank)}개 · RRF 후보 {len(candidates)}개")
    print("RRF   청크    BM25   벡터")
    for rank, chunk_id in enumerate(candidates, 1):
        print(f"{rank:>3}   {chunk_id:<7} {bm25_position.get(chunk_id, '—'):>3}   "
              f"{vector_position[chunk_id]:>4}")


if __name__ == "__main__":
    main()

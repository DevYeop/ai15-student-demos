"""화요일에 만든 청크와 E5 벡터를 읽습니다."""

import sqlite3
import sys
from collections import defaultdict
from pathlib import Path
from struct import unpack

from qdrant_client import QdrantClient, models
from rank_bm25 import BM25Okapi

TUESDAY = Path(__file__).resolve().parents[2] / "week-02-tuesday-pdf-rag"
sys.path.insert(0, str(TUESDAY))

from models import infer, rerank
from read_pdf import PDF, bigrams

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
SIZE = 384
COLLECTION = "recycling"
RRF_K = 60
CANDIDATES = 8


def load_rows():
    database = TUESDAY / "basics-vectors.sqlite3"
    if not PDF.is_file() or not database.is_file():
        raise SystemExit("수요일 README의 준비 항목에 따라 화요일 PDF와 벡터 DB를 준비하세요.")
    # 화요일 DB는 읽기 전용으로 엽니다.
    with sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True) as db:
        return db.execute("SELECT id, text, pages, vector FROM chunks ORDER BY rowid").fetchall()


def query_vector():
    return infer("e5", [f"query: {QUESTION}"])[0]


def open_collection(rows, *, with_payload=True, restricted_id=None):
    client = QdrantClient(":memory:")
    client.create_collection(
        COLLECTION,
        vectors_config=models.VectorParams(size=SIZE, distance=models.Distance.COSINE),
    )
    points = []
    for point_id, (chunk_id, text, pages, raw_vector) in enumerate(rows):
        vector = list(unpack(f"<{SIZE}f", raw_vector))
        if not with_payload:
            points.append(models.PointStruct(id=point_id, vector=vector))
            continue
        access = "instructor" if chunk_id == restricted_id else "public"
        page_numbers = [int(page) for page in pages.split(",")]
        payload = {"chunk_id": chunk_id, "text": text,
                   "page": page_numbers, "access_level": access}
        points.append(models.PointStruct(id=point_id, vector=vector, payload=payload))
    client.upsert(COLLECTION, points=points, wait=True)
    return client


def query_points(client, vector, *, limit, filters=None):
    return client.query_points(
        COLLECTION, query=vector, limit=limit, query_filter=filters, with_payload=True,
    ).points


def vector_ranking(rows):
    with_vectors = open_collection(rows)
    hits = query_points(with_vectors, query_vector(), limit=len(rows))
    return [hit.payload["chunk_id"] for hit in hits]


def bm25_scores(rows):
    search = BM25Okapi([bigrams(text) for _, text, _, _ in rows])
    scores = search.get_scores(bigrams(QUESTION))
    pairs = [(row[0], score) for row, score in zip(rows, scores, strict=True) if score > 0]
    return sorted(pairs, key=lambda pair: -pair[1])


def fuse(bm25_rank, vector_rank):
    scores = defaultdict(float)
    for ranking in (bm25_rank, vector_rank):
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] += 1 / (RRF_K + rank)
    ordered = sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))
    return ordered[:CANDIDATES]

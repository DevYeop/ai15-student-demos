"""화요일에 만든 청크와 E5 벡터를 읽습니다."""

import sqlite3
import sys
from pathlib import Path
from struct import unpack

from qdrant_client import QdrantClient, models

TUESDAY = Path(__file__).resolve().parents[1] / "week-02-tuesday-pdf-rag"
sys.path.insert(0, str(TUESDAY))

from models import infer
from read_pdf import PDF

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
SIZE = 384
COLLECTION = "recycling"


def load_rows():
    database = TUESDAY / "basics-vectors.sqlite3"
    if not PDF.is_file() or not database.is_file():
        raise SystemExit("화요일 README에 따라 PDF를 받고 examples/02_store.py를 실행하세요.")
    # 화요일 DB는 읽기 전용으로 엽니다.
    with sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True) as db:
        return db.execute("SELECT id, text, pages, vector FROM chunks ORDER BY rowid").fetchall()


def query_vector():
    return infer("e5", [f"query: {QUESTION}"])[0]


def open_collection(rows, *, restricted_id=None):
    client = QdrantClient(":memory:")
    client.create_collection(
        COLLECTION,
        vectors_config=models.VectorParams(size=SIZE, distance=models.Distance.COSINE),
    )
    points = []
    for point_id, (chunk_id, text, pages, raw_vector) in enumerate(rows):
        access = "instructor" if chunk_id == restricted_id else "public"
        vector = list(unpack(f"<{SIZE}f", raw_vector))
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

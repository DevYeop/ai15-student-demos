import json
import os
from pathlib import Path
import sqlite3
import struct
import sys

import psycopg
import sqlite_vec
from psycopg.rows import dict_row

TUESDAY = Path(__file__).resolve().parents[1] / "week-02-tuesday-pdf-rag"
sys.path.insert(0, str(TUESDAY))

from models import embed, rerank
from read_pdf import bigrams

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
LAB_QUESTION = "AI 실습실에서 튀김하고 남은 식용유는 어디에 버려요?"
UNKNOWN = "우리 아파트 식용유 수거함은 몇 동 앞에 있어요?"
PRIVATE_ID = "lab:oil"
DIMENSIONS = 384


def terms(text):
    return sorted(set(bigrams(text)))


def vector_literal(blob):
    return json.dumps(struct.unpack(f"<{DIMENSIONS}f", blob), separators=(",", ":"))


def open_postgres():
    return psycopg.connect(os.environ["AI15_THU_DATABASE_URL"], row_factory=dict_row,
                           connect_timeout=5, prepare_threshold=None)


def open_tuesday():
    path = Path(os.environ.get("AI15_THU_SQLITE", TUESDAY / "basics-vectors.sqlite3")).resolve()
    db = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
    except Exception:
        db.close()
        raise
    return db

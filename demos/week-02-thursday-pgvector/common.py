import csv
import json
import os
from pathlib import Path
import re
import sqlite3
import struct
import sys

import psycopg
import sqlite_vec
from psycopg.rows import dict_row

TUESDAY = Path(__file__).resolve().parents[1] / "week-02-tuesday-pdf-rag"
sys.path.insert(0, str(TUESDAY))

from models import embed, rerank

QUESTION = "튀김하고 남은 식용유는 어디에 버려요?"
PAYROLL_QUESTION = "9급 1호봉의 연 기본급은 얼마예요?"
GUIDE_QUESTION = "보수 관련 문의는 어디에 하나요?"
UNKNOWN = "9급 1호봉의 실제 실수령액은 얼마예요?"
GUIDE_ID = "guide:contact"
GUIDE_ANSWER = "보수 관련 문의는 인사팀에 접수합니다."
SALARY_TITLE = "2026년 9급 연 기본급표"
SALARY_URL = "https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/"
DIMENSIONS = 384


def load_salary_rows():
    with Path(__file__).with_name("salary_schedule.csv").open(encoding="utf-8", newline="") as source:
        return [(int(row["step"]), int(row["monthly_base_won"])) for row in csv.DictReader(source)]


def salary_line(step, monthly_base):
    return f"9급 {step}호봉 연 기본급(월봉급 × 12)은 {monthly_base * 12:,}원입니다."


def terms(text):
    letters = "".join(re.findall(r"[가-힣A-Za-z0-9]+", text.lower()))
    return sorted({letters[index:index + 2] for index in range(len(letters) - 1)})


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

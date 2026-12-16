from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


def submit(path, key, protected):
    with closing(sqlite3.connect(path)) as db, db:
        sql = "INSERT INTO jobs (request_key) VALUES (?)"
        if protected:
            sql += " ON CONFLICT(request_key) DO NOTHING"
        inserted = db.execute(sql, (key,))
        if inserted.rowcount == 0:
            existing = db.execute("SELECT id FROM jobs WHERE request_key = ?", (key,))
            return existing.fetchone()[0]

        job_id = inserted.lastrowid
        # 실습용 과금 기록을 작업과 같은 트랜잭션에 저장합니다.
        db.execute("INSERT INTO charges (job_id) VALUES (?)", (job_id,))
        return job_id


def demo(path, protected):
    unique = "UNIQUE" if protected else ""
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(f"CREATE TABLE jobs (id INTEGER PRIMARY KEY, request_key TEXT NOT NULL {unique})")
        db.execute("CREATE TABLE charges (job_id INTEGER PRIMARY KEY)")

    # 첫 응답을 못 받은 상황에서 같은 키의 재전송 두 건이 겹친다고 가정합니다.
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = [pool.submit(submit, path, "draft-101", protected) for _ in range(2)]
        job_ids = [request.result() for request in pending]

    with closing(sqlite3.connect(path)) as db:
        jobs = db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        charges = db.execute("SELECT COUNT(*) FROM charges").fetchone()[0]
    print(f"{'수정 후' if protected else '수정 전'} | 요청 2건 → 작업 {jobs}건 → 과금 {charges}건 | 응답 작업 ID {job_ids}")

    assert jobs == charges == (1 if protected else 2)
    assert (job_ids[0] == job_ids[1]) == protected
    if protected:
        new_id = submit(path, "draft-102", protected=True)
        assert new_id != job_ids[0]
        print(f"새 키 draft-102 | 새 작업 ID {new_id}")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        demo(Path(temp) / "before.db", protected=False)
        demo(Path(temp) / "after.db", protected=True)

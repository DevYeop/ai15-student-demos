import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import perf_counter


def compare(connect, placeholder):
    with closing(connect()) as setup:
        setup.execute("CREATE TABLE IF NOT EXISTS drafts (id INTEGER PRIMARY KEY, status TEXT)")
        setup.execute("INSERT INTO drafts VALUES (101, '대기'), (102, '대기')")
        setup.commit()

    for target in (102, 101):
        started = Event()
        finished = Event()
        result = {}

        def update_b():
            try:
                with closing(connect()) as db:
                    started.set()
                    start = perf_counter()
                    db.execute(f"UPDATE drafts SET status = '검토' WHERE id = {placeholder}", (target,))
                    db.commit()
                    result["seconds"] = perf_counter() - start
            except Exception as error:
                result["error"] = error
            finally:
                finished.set()

        with closing(connect()) as a:
            a.execute("UPDATE drafts SET status = '확정' WHERE id = 101")
            b = Thread(target=update_b)
            b.start()
            opened = started.wait(5)
            before_commit = opened and finished.wait(2)
            a.commit()
        b.join()
        if "error" in result:
            raise result["error"]
        if not opened:
            raise RuntimeError("B가 5초 안에 DB 연결을 열지 못했습니다.")
        timing = "A 커밋 전 완료" if before_commit else "A 커밋 뒤 완료"
        print(f"B → {target}번 | {result['seconds']:.2f}초 | {timing}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--postgres", help="실습 전용 PostgreSQL DB 접속 주소")
    args = parser.parse_args()
    if args.postgres:
        import psycopg

        # 공유 DB에서도 기존 테이블을 건드리지 않도록 전용 스키마를 씁니다.
        from uuid import uuid4

        schema = "lock_demo_" + uuid4().hex
        with psycopg.connect(args.postgres, autocommit=True) as admin:
            admin.execute(f"CREATE SCHEMA {schema}")
            try:
                compare(lambda: psycopg.connect(
                    args.postgres, connect_timeout=5,
                    options=f"-c search_path={schema} -c statement_timeout=8000"), "%s")
            finally:
                admin.execute(f"DROP SCHEMA {schema} CASCADE")
    else:
        with TemporaryDirectory() as temp:
            path = Path(temp) / "drafts.db"
            with closing(sqlite3.connect(path)) as db:
                db.execute("PRAGMA journal_mode=WAL")
            compare(lambda: sqlite3.connect(path, timeout=8), "?")


if __name__ == "__main__":
    main()

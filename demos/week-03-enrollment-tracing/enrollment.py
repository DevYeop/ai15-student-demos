"""수강신청이 두 번 저장되는 상황을 재현하고 수정 전후를 비교합니다."""

import argparse
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import median
from threading import Barrier, Lock
from time import perf_counter, sleep
from uuid import uuid4


STUDENT = "student-1"
COURSE = "python-101"


class Enrollment:
    def __init__(self, mode):
        self.mode = mode
        self.db = sqlite3.connect(":memory:", isolation_level=None, check_same_thread=False)
        self.db.execute("CREATE TABLE enrollments (student TEXT NOT NULL, course TEXT NOT NULL)")
        if mode == "after":
            self.db.execute("CREATE UNIQUE INDEX one_enrollment ON enrollments(student, course)")
        # 한 연결을 여러 요청이 공유하므로, SQL 문장 하나씩만 실행합니다.
        self.lock = Lock()
        self.started = perf_counter()

    def count(self):
        with self.lock:
            return self.db.execute(
                "SELECT COUNT(*) FROM enrollments WHERE student = ? AND course = ?", (STUDENT, COURSE)
            ).fetchone()[0]

    def enroll(self, request_id, pause):
        steps = []
        started = perf_counter()

        def record(event, **details):
            steps.append({"request_id": request_id, "event": event,
                          "at_ms": round((perf_counter() - self.started) * 1000, 3), **details})

        record("received", student=STUDENT, course=COURSE)
        existing = self.count()
        record("read_count", rows=existing)
        # 실습에서 두 요청이 조회를 마치고 나란히 저장하도록 기다립니다.
        pause()
        inserted = 0
        with self.lock:
            if self.mode == "before" and existing == 0:
                # 조회한 뒤 다른 요청이 먼저 저장해도, 처음 읽은 값은 그대로입니다.
                inserted = self.db.execute(
                    "INSERT INTO enrollments VALUES (?, ?)", (STUDENT, COURSE)
                ).rowcount
            elif self.mode == "after":
                # 같은 교육생·강좌 조합은 UNIQUE 제약이 막습니다. 충돌하면 0행이 추가됩니다.
                inserted = self.db.execute(
                    "INSERT INTO enrollments VALUES (?, ?) ON CONFLICT(student, course) DO NOTHING",
                    (STUDENT, COURSE),
                ).rowcount
            record("insert", rows=inserted)

        status = 201 if inserted else 409
        elapsed = round((perf_counter() - started) * 1000, 3)
        record("response", status=status, elapsed_ms=elapsed)
        return {"status": status, "steps": steps, "elapsed_ms": elapsed}


def compare(rounds):
    for mode in ("before", "after"):
        correct, times = 0, []
        with ThreadPoolExecutor(max_workers=2) as pool:
            for number in range(1, rounds + 1):
                enrollment = Enrollment(mode)
                with closing(enrollment.db):
                    # 두 요청이 모두 0건을 읽을 때까지 어느 쪽도 저장하지 않습니다.
                    ready = Barrier(2, timeout=5)
                    results = [pool.submit(enrollment.enroll, request_id, ready.wait)
                               for request_id in ("A", "B")]
                    results = [future.result() for future in results]
                    statuses = sorted(result["status"] for result in results)
                    rows = enrollment.count()
                    correct += statuses == [201, 409] and rows == 1
                    times.extend(result["elapsed_ms"] for result in results)
                    if number == 1:
                        print(f"\n[{mode} · 첫 번째 실험]")
                        steps = [step for result in results for step in result["steps"]]
                        for step in sorted(steps, key=lambda item: item["at_ms"]):
                            print(json.dumps(step))
                        print(f"최종 저장 {rows}건")
        print(f"{mode} | 정상 {correct}/{rounds} | "
              f"응답 시간 중앙값 {median(times):.3f} ms · 최댓값 {max(times):.3f} ms")


def serve(mode, host, port):
    enrollment = Enrollment(mode)
    page = Path(__file__).with_name("index.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def send_body(self, status, content_type, body):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, payload):
            self.send_body(status, "application/json", json.dumps(payload).encode())

        def do_GET(self):
            if self.path == "/":
                self.send_body(200, "text/html; charset=utf-8", page)
            elif self.path == "/state":
                self.send_json(200, {"mode": mode, "rows": enrollment.count()})
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != "/enroll":
                self.send_error(404)
                return
            result = enrollment.enroll(uuid4().hex[:8], lambda: sleep(0.3))
            for step in result["steps"]:
                print(json.dumps(step), flush=True)
            self.send_json(result["status"], result)

        def log_message(self, format, *args):
            # 서버의 기본 접속 로그를 숨겨 신청 단계별 JSON 로그에 집중합니다.
            pass

    with ThreadingHTTPServer((host, port), Handler) as server:
        print(f"[{mode}] http://{host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("before", "after"), default="before")
    parser.add_argument("--compare", type=int, metavar="ROUNDS")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    options = parser.parse_args()
    if options.compare is None:
        serve(options.mode, options.host, options.port)
    elif options.compare < 1:
        parser.error("--compare must be at least 1")
    else:
        compare(options.compare)

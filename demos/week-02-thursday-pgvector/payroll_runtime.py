"""Streamlit이 켜질 때 실습 DB와 질문 서버를 한 번 시작합니다."""

import atexit
from http.server import HTTPServer
from importlib import import_module
import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
from threading import Thread

DEMO = Path(__file__).resolve().parent
MODELS_DEMO = DEMO.parent / "week-02-tuesday-pdf-rag"
PGLITE_CLI = DEMO / "node_modules/@electric-sql/pglite-socket/dist/scripts/server.js"


def start_database():
    node = shutil.which("node")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not node or not npm:
        raise RuntimeError("Node.js 24와 npm을 설치하세요.")
    if not (MODELS_DEMO / "node_modules/onnxruntime-web/package.json").is_file():
        subprocess.run([npm, "ci"], cwd=MODELS_DEMO, check=True)
    if not PGLITE_CLI.is_file():
        subprocess.run([
            npm, "install", "--prefix", str(DEMO), "--no-save", "--no-package-lock", "--no-audit", "--no-fund",
            "@electric-sql/pglite@0.6.3", "@electric-sql/pglite-socket@0.3.3",
            "@electric-sql/pglite-pgvector@0.1.3",
        ], cwd=DEMO, check=True)

    # 포트 0을 요청하면 운영체제가 비어 있는 로컬 포트를 고릅니다.
    process = subprocess.Popen([
        node, str(PGLITE_CLI), "--host=127.0.0.1", "--port=0", "--db=memory://",
        "--extensions=@electric-sql/pglite-pgvector:vector",
    ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    ready = Queue()

    def read_output():
        for line in process.stdout:
            label, _, address = line.partition("PGLiteSocketServer listening on ")
            if address and not label.strip():
                ready.put(json.loads(address)["port"])
        ready.put(None)

    Thread(target=read_output, daemon=True).start()
    try:
        port = ready.get(timeout=30)
        if port is None:
            raise RuntimeError("PGlite가 시작되기 전에 종료됐어요.")
    except (Empty, RuntimeError) as error:
        stop_database(process)
        raise RuntimeError("PGlite를 시작할 수 없어요.") from error
    return process, port


def stop_database(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def start_runtime():
    database, db_port = start_database()
    os.environ["AI15_THU_DATABASE_URL"] = (
        f"postgresql://postgres:postgres@127.0.0.1:{db_port}/postgres?sslmode=disable"
    )
    try:
        import_module("01_seed").seed()
        server = HTTPServer(("127.0.0.1", 0), import_module("05_server").Handler)
    except Exception:
        stop_database(database)
        raise
    Thread(target=server.serve_forever, daemon=True).start()

    def stop():
        server.shutdown()
        server.server_close()
        stop_database(database)

    atexit.register(stop)
    return server.server_port

import json
import os
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib import import_module
from secrets import token_urlsafe

from common import PAYROLL_QUESTION, SALARY_TITLE, SALARY_URL

graph = import_module("04_graph").app
# 가상 계정과 가상 비밀번호입니다. 서버의 역할표는 요청 본문이나 쿠키에 저장하지 않습니다.
ACCOUNTS = {"employee": ("employee-demo", "employee"), "hr": ("hr-demo", "hr")}
SESSIONS = {}


def session_role(headers):
    cookies = SimpleCookie()
    try:
        cookies.load(headers.get("Cookie", ""))
    except CookieError:
        return None
    token = cookies.get("ai15_session")
    user = SESSIONS.get(token.value) if token else None  # 서버가 발급한 토큰으로 로그인 계정을 찾습니다.
    return ACCOUNTS[user][1] if user in ACCOUNTS else None


def respond_to_question(question, role):
    state = graph.invoke({"question": question, "role": role})
    rows = state["candidates"]
    keywords = sorted((r["keyword_rank"], r["id"]) for r in rows if r["keyword_rank"] is not None)
    vectors = sorted((r["vector_rank"], r["id"]) for r in rows if r["vector_rank"] is not None)
    return {
        "권한": role,
        "키워드 후보": [key for _, key in keywords],
        "벡터 후보": [key for _, key in vectors],
        "합친 후보": [r["id"] for r in rows],
        "RRF 상위 8": [r["id"] for r in state["fused"]],
        "BGE 상위 3": [{"id": r["id"], "score": round(r["bge"], 4)} for r in state.get("ranked", [])],
        "고정 초안 실행": state.get("drafted", False),
        "문자열 기준 평가": state.get("evaluation"),
        "답변": state["answer"],
        "근거": state["citation"],
        "출처 URL": SALARY_URL if state["citation"] == SALARY_TITLE else "",
    }


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, payload, cookie=None):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path not in ("/login", "/ask"):
            self.reply(HTTPStatus.NOT_FOUND, {"error": "실습 경로는 /login과 /ask입니다."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
        except (ValueError, UnicodeError):
            self.reply(HTTPStatus.BAD_REQUEST, {"error": "JSON 객체를 보내세요."})
            return
        if self.path == "/login":
            user = data.get("user")
            account = ACCOUNTS.get(user) if isinstance(user, str) else None
            if not account or data.get("password") != account[0]:
                self.reply(HTTPStatus.UNAUTHORIZED, {"error": "가상 계정을 확인하세요."})
                return
            token = token_urlsafe(24)
            SESSIONS[token] = user
            self.reply(HTTPStatus.OK, {"user": user}, f"ai15_session={token}; Path=/; HttpOnly; SameSite=Strict")
            return

        role = session_role(self.headers)  # 검색에 쓸 역할은 서버 세션에서 가져옵니다.
        if role is None:
            self.reply(HTTPStatus.UNAUTHORIZED, {"error": "먼저 로그인하세요."})
            return
        question = data.get("question")
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 240:
            self.reply(HTTPStatus.BAD_REQUEST, {"error": "질문을 1~240자로 적으세요."})
            return
        self.reply(HTTPStatus.OK, respond_to_question(question.strip(), role))


if __name__ == "__main__":
    port = int(os.environ.get("AI15_THU_API_PORT", "8010"))
    with HTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"127.0.0.1:{port} | 질문 예시: {PAYROLL_QUESTION}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

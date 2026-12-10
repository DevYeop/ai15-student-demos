import argparse
import json
import os
from http.client import HTTPConnection

from common import GUIDE_ID, GUIDE_QUESTION, PAYROLL_QUESTION, SALARY_TITLE, SALARY_URL, UNKNOWN


def post(path, body, cookie=""):
    port = int(os.environ.get("AI15_THU_API_PORT", "8010"))
    connection = HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        headers = {"Content-Type": "application/json"}
        if cookie:
            headers["Cookie"] = cookie
        connection.request("POST", path, json.dumps(body), headers)
        response = connection.getresponse()
        return response.status, json.load(response), response.getheader("Set-Cookie", "").split(";", 1)[0]
    finally:
        connection.close()


def ask(question, cookie):
    status, payload, _ = post("/ask", {"question": question, "role": "hr"}, cookie)
    assert status == 200, payload
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brief", action="store_true", help="검색 후보와 답변을 한 줄로 표시합니다.")
    args = parser.parse_args()

    assert post("/ask", {"question": PAYROLL_QUESTION})[0] == 401
    assert post("/login", {"user": "hr", "password": "employee-demo"})[0] == 401
    sessions = {}
    for role in ("employee", "hr"):
        status, _, sessions[role] = post("/login", {"user": role, "password": f"{role}-demo"})
        assert status == 200 and sessions[role]

    employee = ask(PAYROLL_QUESTION, sessions["employee"])
    hr = ask(PAYROLL_QUESTION, sessions["hr"])
    assert employee["권한"] == "employee" and hr["권한"] == "hr"
    for group in ("키워드 후보", "벡터 후보", "합친 후보", "RRF 상위 8"):
        assert set(employee[group]) <= {GUIDE_ID}, employee
        assert "salary:1" in hr[group], hr
    assert employee["합친 후보"] == [GUIDE_ID]
    assert not employee["고정 초안 실행"] and employee["근거"] == "" and employee["출처 URL"] == ""
    assert any(row["id"] == "salary:1" for row in hr["BGE 상위 3"])
    assert "25,596,000원" in hr["답변"] and hr["근거"] == SALARY_TITLE
    assert hr["출처 URL"] == SALARY_URL
    assert all(hr["문자열 기준 평가"].values())

    guide = ask(GUIDE_QUESTION, sessions["employee"])
    missing = ask(UNKNOWN, sessions["hr"])
    assert guide["근거"] == "일반 인사 안내" and all(guide["문자열 기준 평가"].values())
    assert not missing["고정 초안 실행"] and missing["근거"] == ""

    for question, result in [(PAYROLL_QUESTION, employee), (PAYROLL_QUESTION, hr),
                             (GUIDE_QUESTION, guide), (UNKNOWN, missing)]:
        if args.brief:
            print(f"{result['권한']} | {question} | 후보 {', '.join(result['합친 후보'])} | {result['답변']}")
        else:
            print(json.dumps({"질문": question, **result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

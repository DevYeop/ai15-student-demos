import argparse
import json
import os
from http.client import HTTPConnection

from common import LAB_QUESTION, PRIVATE_ID, QUESTION, UNKNOWN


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
    status, payload, _ = post("/ask", {"question": question, "role": "instructor"}, cookie)
    assert status == 200, payload
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brief", action="store_true", help="검사와 모델 결과를 요약합니다.")
    args = parser.parse_args()

    assert post("/ask", {"question": QUESTION})[0] == 401
    assert post("/ask", {"question": QUESTION}, "ai15_session=instructor")[0] == 401
    assert post("/login", {"user": "instructor", "password": "learner-demo"})[0] == 401
    sessions = {}
    for user in ("learner", "instructor"):
        status, _, sessions[user] = post("/login", {"user": user, "password": f"{user}-demo"})
        assert status == 200 and sessions[user]
    print("01 | 로그인 전·없는 세션·잘못된 비밀번호 401, 가상 계정 두 개 로그인")

    learner = ask(QUESTION, sessions["learner"])
    instructor = ask(QUESTION, sessions["instructor"])
    for group in ("키워드 후보", "벡터 후보", "합친 후보", "RRF 상위 8"):
        assert PRIVATE_ID not in learner[group], learner
        assert PRIVATE_ID in instructor[group], instructor
    assert all(row["id"] != PRIVATE_ID for row in learner["BGE 상위 3"])
    assert any(row["id"] == PRIVATE_ID for row in instructor["BGE 상위 3"])
    assert learner["권한"] == "public" and instructor["권한"] == "instructor"
    print("02 | 요청 본문의 역할은 무시, 서버 세션이 정한 두 후보군 확인")
    assert learner["고정 초안 실행"] and instructor["고정 초안 실행"]
    assert learner["근거"] == "공개 PDF 8쪽"
    assert instructor["근거"] == "[가상] AI 실습실 공지"
    for result in (learner, instructor):
        assert all(result["문자열 기준 평가"].values())
        assert len(result["RRF 상위 8"]) <= 8
        assert len(result["BGE 상위 3"]) == 3
        assert {row["id"] for row in result["BGE 상위 3"]} <= set(result["RRF 상위 8"])
    print("03 | RRF 상위 8 안에서 BGE 상위 3, 역할별 근거와 문자열 평가 확인")

    learner_lab = ask(LAB_QUESTION, sessions["learner"])
    instructor_lab = ask(LAB_QUESTION, sessions["instructor"])
    for group in ("키워드 후보", "벡터 후보", "합친 후보", "RRF 상위 8"):
        assert PRIVATE_ID not in learner_lab[group], learner_lab
        assert PRIVATE_ID in instructor_lab[group], instructor_lab
    assert learner_lab["BGE 상위 3"] == [] and not learner_lab["고정 초안 실행"]
    assert learner_lab["근거"] == "" and learner_lab["문자열 기준 평가"] is None
    assert any(row["id"] == PRIVATE_ID for row in instructor_lab["BGE 상위 3"])
    assert instructor_lab["근거"] == "[가상] AI 실습실 공지"
    assert instructor_lab["고정 초안 실행"] and all(instructor_lab["문자열 기준 평가"].values())
    print("04 | 같은 실습실 질문, 일반 계정 보류, 강사 계정만 가상 공지 답변")

    missing = ask(UNKNOWN, sessions["instructor"])
    assert missing["합친 후보"], missing
    assert missing["BGE 상위 3"] == [] and not missing["고정 초안 실행"]
    assert missing["문자열 기준 평가"] is None and missing["근거"] == ""
    print("05 | 아파트 위치는 후보가 있어도 리랭크·초안 전에 보류")

    cases = [
        (QUESTION, learner), (QUESTION, instructor),
        (LAB_QUESTION, learner_lab), (LAB_QUESTION, instructor_lab), (UNKNOWN, missing),
    ]

    if args.brief:
        for question, item in cases:
            print(question, item["권한"], item["BGE 상위 3"], item["근거"], item["답변"])
    else:
        for question, item in cases:
            print(json.dumps({"질문": question, **item}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

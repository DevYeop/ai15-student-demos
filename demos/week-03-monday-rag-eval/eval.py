"""실제 검색 그래프를 고정 응답으로 검사합니다. 외부 API 키가 필요 없어요."""

from contextlib import closing
from io import BytesIO
from pathlib import Path
import wave

from ingest import input_graph
from rag import HOLD, answer_graph, embed, open_db

QUESTION = "9급 1호봉의 연 기본급은 얼마예요?"
UNKNOWN = "9급 1호봉의 실제 실수령액은 얼마예요?"
SAMPLES = Path(__file__).with_name("samples")


def test_draft(question, evidence, feedback):
    # 첫 초안에서 금액을 일부러 빼서 답변 평가의 실패와 재작성을 시연합니다.
    for row in evidence:
        if question == QUESTION and "25,596,000원" in row["body"]:
            answer = "25,596,000원입니다." if feedback else "연 기본급(월봉급 × 12)"
            return {"answer": answer, "citations": [row["id"]]}
    return {"answer": "", "citations": []}


def test_judge(question, evidence, draft, sources):
    relevant = question == QUESTION and any("25,596,000원" in row["body"] for row in evidence)
    grounded = bool(sources and draft["answer"] in sources[0]["body"])
    return {"relevant": relevant, "grounded": grounded,
            "answers_question": question == QUESTION and "25,596,000원" in draft["answer"],
            "search_query": "9급 1호봉 연 기본급" if question == QUESTION else "9급 1호봉 실수령액",
            "reason": "질문에서 요청한 금액과 출처를 포함하세요."}


def main():
    with closing(open_db(":memory:")) as db:
        # 유효한 WAV를 넣어 파일 분기를 실행합니다. 전사 응답만 고정합니다.
        sample_audio = BytesIO()
        with wave.open(sample_audio, "wb") as audio:
            audio.setparams((1, 2, 8_000, 0, "NONE", "not compressed"))
            audio.writeframes(b"\0" * 16_000)
        uploads = input_graph(db, embed, lambda *_: "복지 상담은 월요일 오전입니다.")
        for name, audience in [("인사안내.txt", "public"), ("연봉표.txt", "hr")]:
            uploads.invoke({"filename": name, "data": (SAMPLES / name).read_bytes(), "audience": audience})
        uploads.invoke({"filename": "복지.wav", "data": sample_audio.getvalue(), "audience": "public"})
        assert db.execute("SELECT count(*) FROM chunks WHERE location = '전사본'").fetchone()[0] == 1

        ask = answer_graph(db, test_draft, test_judge)
        saved_docs = dict(db.execute("SELECT id, audience FROM chunks").fetchall())
        checks = []
        for label, role, question, expected, attempts in [
            ("직원 · 연 기본급", "employee", QUESTION, HOLD, 3),
            ("인사팀 · 연 기본급", "hr", QUESTION, "25,596,000원입니다.", 2),
            ("인사팀 · 실수령액", "hr", UNKNOWN, HOLD, 3),
        ]:
            result = ask.invoke({"role": role, "question": question})
            candidate_ids = {key for event in result["trace"] for ids in event.get("검색 순위", {}).values() for key in ids}
            allowed = role == "hr" or all(saved_docs[key] == "public" for key in candidate_ids)
            citation = [row["filename"] for row in result["sources"]]
            expected_citation = [] if expected == HOLD else ["연봉표.txt"]
            passed = (allowed and result["answer"] == expected and result["attempt"] == attempts
                      and citation == expected_citation)
            checks.append(passed)
            print(f"{'PASS' if passed else 'FAIL'} | {label} | {result['attempt']}회 | {result['answer']}")
            if citation:
                print("  출처", ", ".join(citation))
        print(f"통과 {sum(checks)}/{len(checks)}")
        return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())

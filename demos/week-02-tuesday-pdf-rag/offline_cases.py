"""Claude 응답을 사람이 미리 작성한 데모 입력. 검색은 실제 모델이 실행한다."""


def claim(text, chunk_id, page):
    return {"claims": [{"text": text, "chunk_id": chunk_id, "pages": [page]}]}


def verdict(passed, reason):
    return {"passed": passed, "reason": reason}


def run_offline(answer_question):
    print("오프라인 시연 · 검색은 실제 실행, 답변·검사·검색어 변경은 준비한 모의 응답")
    unavailable = {"claims": []}
    no_evidence = verdict(False, "직접 답할 주장이 없습니다.")
    cases = [
        (
            "검색어를 바꾸어 폐식용유 근거 찾기",
            "튀김하고 남은 기름은 어디에 가져가요?", True,
            [
                unavailable, no_evidence, verdict(False, "기름을 가져갈 장소에 답하지 않았습니다."),
                {"query": "폐식용유 튀김 기름 지자체 민간 수거장소 전용수거함 배출"},
                claim("폐식용유는 지자체나 민간 수거장소 또는 전용 수거함에 가져가세요.", "8:8", 8),
                verdict(True, "8쪽 폐식용유 행에 수거장소와 전용수거함이 나옵니다."),
                verdict(True, "튀김 기름을 가져갈 장소를 알려줍니다."),
            ],
        ),
        (
            "원문에 있는 말도 질문에 답하지 못할 수 있음",
            "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?", True,
            [
                claim("우유팩은 내용물을 비우고 물로 헹군 뒤 말립니다.", "1:2", 1),
                verdict(True, "1쪽 종이팩 행에 비우고 헹군 뒤 말리라는 안내가 있습니다."),
                verdict(False, "전용수거함이 없을 때 어디에 내는지 빠졌습니다."),
                {"query": "종이팩 우유팩 전용수거함이 없는 경우 종이류 수거함 배출"},
                claim("전용수거함이 없으면 다른 종이류와 구분되도록 가급적 묶어 종이류 수거함에 배출하세요.", "1:2", 1),
                verdict(True, "1쪽 종이팩 행에 전용수거함이 없을 때의 요령이 나옵니다."),
                verdict(True, "전용수거함이 없을 때 사용할 수거함과 준비 방법을 알려줍니다."),
            ],
        ),
        (
            "아파트 안 수거함의 위치는 보류",
            "우리 아파트 우유팩 수거함은 몇 동 앞에 있어요?", False,
            [
                claim("우유팩은 종이팩 전용 수거함에 배출합니다.", "1:2", 1),
                verdict(True, "1쪽 종이팩 행에 전용 수거함 안내가 있습니다."),
                verdict(False, "아파트의 어느 동 앞인지 알려주지 않습니다."),
                {"query": "아파트 종이팩 우유팩 전용수거함 설치 위치 몇 동 앞"},
                unavailable, no_evidence, verdict(False, "검색한 원문에 해당 아파트의 위치 정보가 없습니다."),
            ],
        ),
    ]

    for title, question, expected, responses in cases:
        print(f"\n{'=' * 12} {title}\n질문 · {question}", flush=True)
        samples = iter(responses)
        accepted = answer_question(question, lambda _, schema: schema.model_validate(next(samples)))
        if accepted != expected or next(samples, None) is not None:
            raise RuntimeError(f"모의 응답을 사용한 시연 결과가 기대와 다릅니다. {title}")

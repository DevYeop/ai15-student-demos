import json

from answer_pdf import Draft, Verdict
from offline_cases import claim
from read_pdf import read_chunks

original_question = "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?"
chunk_id = "1:2"
cited_page = 1  # 초안이 출처로 적은 쪽입니다.
draft = Draft.model_validate(claim("우유팩은 내용물을 비우고 물로 헹군 뒤 말립니다.", chunk_id, cited_page))
evidence = {chunk_id: read_chunks()[chunk_id]["sources"]}
answer = draft.claims[0]
draft_json = draft.model_dump_json()

# 인용한 쪽이 앞에 놓인 원문에 있는지는 코드로 확인합니다.
citation_ok = bool(answer.pages) and set(answer.pages) <= evidence.get(answer.chunk_id, {}).keys()
# 근거 충실도에는 인용 원문과 초안을 줍니다.
grounding_prompt = (
    f"인용 원문(청크 ID별 PDF 쪽과 본문) · {json.dumps(evidence, ensure_ascii=False)}\n"
    f"초안 · {draft_json}\n"
    "각 주장을 인용한 쪽이 뒷받침하는지 확인하세요."
)
# 검색어를 바꾼 뒤에도 답변 관련성·유용성에는 원래 질문과 초안을 줍니다.
usefulness_prompt = (
    f"원래 질문 · {original_question}\n"
    f"초안 · {draft_json}\n"
    "초안이 질문의 대상과 조건에 실제로 답했는지 확인하세요. 빠진 조건을 적으세요."
)

# 판정은 사람이 미리 읽고 적었습니다. 실제 코드와 같은 Verdict 형식을 씁니다.
grounding = Verdict(passed=True, reason="1쪽에 내용물을 비우고 물로 헹군 뒤 말리라는 요령이 있습니다.")
usefulness = Verdict(passed=False, reason="전용수거함이 없을 때 어디에 내는지 빠졌습니다.")
grounding_reason = grounding.reason if citation_ok else "초안이 인용한 쪽이 제공된 원문에 없습니다."

print("교육용 모의 초안과 판정 · Claude 호출 없이 미리 준비한 값")
print(f"\n근거 충실도 검사 입력\n{grounding_prompt}")
print("인용 쪽 검사 ·", citation_ok)
print("근거 충실도 ·", citation_ok and grounding.passed, "·", grounding_reason)
print(f"\n답변 관련성·유용성 검사 (Answer Relevance) 입력\n{usefulness_prompt}")
print("답변 관련성·유용성 ·", usefulness.passed, "·", usefulness.reason)

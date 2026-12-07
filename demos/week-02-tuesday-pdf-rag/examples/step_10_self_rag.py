from read_pdf import read_chunks

question = "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?"
draft = "우유팩은 내용물을 비우고 물로 헹군 뒤 말립니다."
evidence = read_chunks()["1:2"]["sources"][1]
retry_query = "종이팩 전용수거함이 없을 때 종이류 수거함"

# 이 사례에서는 초안과 PDF 양쪽에 세척과 건조 안내가 있는지 봅니다.
grounded = (
    "헹군 뒤 말립니다" in draft
    and "내용물을 비우고 물로 헹구는" in evidence
    and "말린 후 배출" in evidence
)
# 원래 질문은 배출 장소를 묻습니다. 수거함 이름이 초안에 있는지 봅니다.
useful = "종이류 수거함" in draft

print("Self-RAG 입문 · 이 사례에 맞춰 적어 둔 조건으로 다음 행동을 고릅니다.")
print("논문에서는 모델이 학습한 reflection tokens로 검색 필요성, 자료 관련성, 근거, 유용성을 표시합니다.")
print(f"원래 질문 · {question}")
print(f"모의 초안 · {draft}")
print(f"인용 원문 · PDF 1쪽 · {evidence}")
print("근거 충실도 ·", grounded)
print("답변 관련성·유용성 ·", useful)

# 두 기준을 통과하면 답변을 내고, 부족한 정보로 검색할 말이 있으면 다시 찾습니다.
if grounded and useful:
    print("다음 행동 · 답변 출력")
elif retry_query:
    print(f"다음 행동 · 재검색 · {retry_query}")
else:
    print("다음 행동 · 답변 보류")

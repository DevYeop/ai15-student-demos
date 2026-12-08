question = "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?"
draft = "우유팩은 내용물을 비우고 물로 헹군 뒤 말립니다."
evidence = "내용물을 비우고 물로 헹구는 등 이물질을 제거하고 말린 후 배출"

# 사람이 원문과 질문을 읽고 미리 적어 둔 교육용 판정입니다.
grounded = True
relevant = False

print("교육용 모의 판정 · 사람이 미리 읽고 적은 값")
print(f"\n근거 충실도 검사 입력\nPDF 1쪽 발췌 · {evidence}\n초안 · {draft}")
print("근거 충실도 ·", grounded, "· PDF 1쪽에 세척 안내가 있습니다.")

print(f"\n답변 관련성·유용성 검사 (Answer Relevance) 입력\n원래 질문 · {question}\n초안 · {draft}")
print("답변 관련성·유용성 ·", relevant, "· 전용수거함이 없을 때 어디에 내는지 빠졌습니다.")

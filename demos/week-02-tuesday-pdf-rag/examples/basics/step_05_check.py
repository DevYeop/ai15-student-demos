from examples.basics.step_03_search import QUESTION

draft = "우유팩은 내용물을 비우고 물로 헹군 뒤 말립니다."

# 수업용 모의 판정입니다. PDF 1쪽에는 세척과 건조 안내가 있습니다.
has_support = True
# 원래 질문은 전용 통이 없을 때 버릴 장소를 묻습니다.
answers_question = False

print(QUESTION)
print(f"초안: {draft}")
print(f"근거가 있나요? {has_support} / 질문에 답했나요? {answers_question}")
if has_support and answers_question:
    print("답변을 보여 줍니다.")
else:
    print("다시 검색하거나 답변을 보류합니다.")

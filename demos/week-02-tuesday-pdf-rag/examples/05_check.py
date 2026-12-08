question = "튀김하고 남은 식용유는 어디에 버려요?"
draft = "이물질이 섞이지 않게 모아 주세요."

# 수업용 모의 판정입니다. 이물질이 섞이지 않게 모으라는 안내가 PDF 8쪽에 있습니다.
has_support = True
# 초안에는 질문에서 물어본 수거 장소가 빠져 있습니다.
answers_question = False

print(question)
print(f"초안: {draft}")
print(f"근거가 있나요? {has_support} / 질문에 답했나요? {answers_question}")
if has_support and answers_question:
    print("답변을 보여 줍니다.")
else:
    print("다시 검색하거나 답변을 보류합니다.")

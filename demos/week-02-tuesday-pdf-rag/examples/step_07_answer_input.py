import json

from answer_pdf import Draft
from offline_cases import claim
from search_pdf import QUESTION, retrieve

top_k = 3  # 재정렬 순위에서 원문을 가져올 청크 수입니다.
ranking = retrieve(QUESTION)
selected = ranking["rerank"][:top_k]
evidence = {chunk_id: ranking["chunks"][chunk_id]["sources"] for chunk_id in selected}

# 원래 질문과 청크 ID별 PDF 쪽·원문이 답변 모델의 입력에 함께 들어갑니다.
prompt = (
    f"원래 질문: {QUESTION}\n"
    f"PDF 원문(청크 ID별 쪽과 본문): {json.dumps(evidence, ensure_ascii=False, indent=2)}\n"
    "주장마다 원문이 있는 청크 ID와 쪽을 붙이세요. 근거를 찾지 못하면 claims를 빈 배열로 반환하세요."
)
print(f"\n답변 입력 · 청크 {', '.join(selected)}\n{prompt}")

# 사람이 쓴 답변을 실제 코드와 같은 Draft 형식으로 읽어 봅니다.
sample_id, sample_page = "1:2", 1
if sample_page in evidence.get(sample_id, {}):
    sample = claim("전용수거함이 없으면 가급적 묶어 종이류 수거함에 배출하세요.", sample_id, sample_page)
else:
    sample = {"claims": []}
draft = Draft.model_validate(sample)
print("\n교육용 모의 답변 · Claude 호출 없이 미리 준비한 값")
print(draft.model_dump_json(indent=2))

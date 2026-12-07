from dotenv import load_dotenv
from openai import OpenAI
from faq import FAQ, QUESTIONS

load_dotenv()
client = OpenAI()
model = "text-embedding-3-small"
threshold = 0.40

# 준비는 한 번만 합니다. 문서 벡터를 두 질문에서 재사용합니다.
documents = client.embeddings.create(model=model, input=FAQ).data
for question in QUESTIONS:
    # 찾기 · 질문이 바뀔 때마다 문서와의 코사인 유사도를 다시 구합니다.
    query = client.embeddings.create(model=model, input=question).data[0].embedding
    scores = [sum(a * b for a, b in zip(query, doc.embedding)) for doc in documents]
    best = scores.index(max(scores))
    print(f"\n{question} (검색 1위 점수 {scores[best]:.3f})")

    # 점수가 낮으면 답에 쓸 근거가 부족하므로 답변 모델을 부르지 않습니다.
    if scores[best] < threshold:
        print("자료에 없어요.")
        continue

    # 붙이기 → 답하기 · 찾은 문서를 질문과 함께 보내 답의 근거를 줍니다.
    response = client.responses.create(
        model="gpt-4.1-mini", store=False,
        instructions="자료만 보고 한 문장으로 답하세요. 근거가 없으면 '자료에 없어요.'라고 답하세요.",
        input=f"자료: {FAQ[best]}\n질문: {question}",
    )
    print(response.output_text)

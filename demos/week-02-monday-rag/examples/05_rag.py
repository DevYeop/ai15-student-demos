from dotenv import load_dotenv
from openai import DefaultHttpxClient, OpenAI
from faq import FAQ, QUESTIONS
from rag_answer import answer_from_doc

load_dotenv()
client = OpenAI(
    base_url="https://api.openai.com/v1",
    http_client=DefaultHttpxClient(trust_env=False, follow_redirects=False),
)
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

    # 붙이기 → 답하기 · 찾은 문서를 질문과 함께 Claude에 보내 답의 근거를 줍니다.
    print(answer_from_doc(FAQ[best], question))

from dotenv import load_dotenv
from openai import DefaultHttpxClient, OpenAI
from faq import FAQ, QUESTIONS

load_dotenv()
client = OpenAI(
    base_url="https://api.openai.com/v1",
    http_client=DefaultHttpxClient(trust_env=False, follow_redirects=False),
)

# FAQ 한 항목을 문서 한 조각으로 보고, 조각마다 벡터 하나를 만듭니다.
documents = client.embeddings.create(model="text-embedding-3-small", input=FAQ).data
question = QUESTIONS[1] # 🦁🦁🦁 질문을 바꿔보자
# 질문도 같은 모델로 바꿔야 문서 벡터와 비교할 수 있습니다.
query = client.embeddings.create(model="text-embedding-3-small", input=question).data[0].embedding

# 문서마다 코사인 유사도를 계산하고, 가장 높은 점수의 위치를 찾습니다.
# ⭐⭐⭐ 나이브 RAG의 문제는, 내용과 무관하게 가장 유사한 걸 찾아주기만 한다는 것 ⭐⭐⭐
# ⭐⭐⭐ 나이브 RAG의 문제는, 내용과 무관하게 가장 유사한 걸 찾아주기만 한다는 것 ⭐⭐⭐
# ⭐⭐⭐ 나이브 RAG의 문제는, 내용과 무관하게 가장 유사한 걸 찾아주기만 한다는 것 ⭐⭐⭐ LLM의 토큰예측기의 한계와 비슷한 상황이 연출됨.
scores = [sum(a * b for a, b in zip(query, doc.embedding)) for doc in documents]
best = scores.index(max(scores))
print("질문:", question)
print(f"검색 1위 ({scores[best]:.3f}):", FAQ[best])

from pathlib import Path
import chromadb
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
# 파일로 저장하면 프로그램을 껐다 켜도 문서 벡터를 재사용합니다.
db = chromadb.PersistentClient(path=str(Path(__file__).resolve().parents[1] / ".chroma"))
collection = db.get_or_create_collection("faq", embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
if collection.count() == 0:
    documents = client.embeddings.create(model=model, input=FAQ).data
    collection.add(ids=[str(i) for i in range(len(FAQ))], documents=FAQ, embeddings=[doc.embedding for doc in documents])
    print(f"Chroma에 문서 {collection.count()}개 저장")
else:
    print(f"Chroma에 저장된 문서 {collection.count()}개 재사용")
for question in QUESTIONS:
    query = client.embeddings.create(model=model, input=question).data[0].embedding
    result = collection.query(query_embeddings=[query], n_results=1)
    # Chroma는 가까울수록 작은 거리를 줍니다. 1에서 빼면 05의 유사도와 비교할 수 있습니다.
    score = 1 - result["distances"][0][0]
    print(f"\n{question} (검색 1위 점수 {score:.3f})")
    if score < 0.40:
        print("자료에 없어요.")
        continue
    # 저장소만 달라졌으므로 05와 같은 함수로 Claude에 문서를 보냅니다.
    print(answer_from_doc(result["documents"][0][0], question))

from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from openai import DefaultHttpxClient, OpenAI
from faq import FAQ, QUESTIONS
from rag_answer import answer_from_doc

load_dotenv()
client = OpenAI(
    base_url="https://api.openai.com/v1",
    http_client=DefaultHttpxClient(trust_env=False, follow_redirects=False),
)
model = "text-embedding-3-small"
documents = client.embeddings.create(model=model, input=FAQ).data
# 노드가 질문, 검색 근거, 답변을 이 상태에 적어 다음 노드로 넘깁니다.
State = TypedDict("State", {"question": str, "found": str, "answer": str})
# 목요일 09의 SQLite 검색 자리에 05의 코사인 유사도 검색을 넣습니다.
def search(state: State):
    query = client.embeddings.create(model=model, input=state["question"]).data[0].embedding
    scores = [sum(a * b for a, b in zip(query, doc.embedding)) for doc in documents]
    return {"found": FAQ[scores.index(max(scores))] if max(scores) >= 0.40 else ""}
# 근거가 있는 경로에서만 Claude에 문서를 보냅니다.
def answer_with_docs(state: State):
    return {"answer": answer_from_doc(state["found"], state["question"])}
def router(state: State):
    return "answer_with_docs" if state["found"] else "answer_unknown"
builder = StateGraph(State).add_node(search).add_node(answer_with_docs)
builder.add_node("answer_unknown", lambda state: {"answer": "자료에 없어요."}).add_edge(START, "search")
builder.add_conditional_edges("search", router, ["answer_with_docs", "answer_unknown"])
graph = builder.add_edge("answer_with_docs", END).add_edge("answer_unknown", END).compile()
for question in QUESTIONS:
    result = graph.invoke({"question": question})
    print(question, "→", router(result), "→", result["answer"])

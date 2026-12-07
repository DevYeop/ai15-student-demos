from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from openai import OpenAI
from faq import FAQ, QUESTIONS

load_dotenv()
client = OpenAI()
model = "text-embedding-3-small"
documents = client.embeddings.create(model=model, input=FAQ).data
# 노드가 질문, 검색 근거, 답변을 이 상태에 적어 다음 노드로 넘깁니다.
State = TypedDict("State", {"question": str, "found": str, "answer": str})
# 목요일 09의 SQLite 검색 자리에 05의 코사인 유사도 검색을 넣습니다.
def search(state: State):
    query = client.embeddings.create(model=model, input=state["question"]).data[0].embedding
    scores = [sum(a * b for a, b in zip(query, doc.embedding)) for doc in documents]
    return {"found": FAQ[scores.index(max(scores))] if max(scores) >= 0.40 else ""}
# 근거가 있는 경로에서만 LLM에 문서를 보냅니다.
def answer_with_docs(state: State):
    prompt = f"자료만 보고 답하세요. 근거가 없으면 '자료에 없어요.'라고 답하세요.\n자료: {state['found']}\n질문: {state['question']}"
    return {"answer": client.responses.create(model="gpt-4.1-mini", input=prompt, store=False).output_text}
def router(state: State):
    return "answer_with_docs" if state["found"] else "answer_unknown"
builder = StateGraph(State).add_node(search).add_node(answer_with_docs)
builder.add_node("answer_unknown", lambda state: {"answer": "자료에 없어요."}).add_edge(START, "search")
builder.add_conditional_edges("search", router, ["answer_with_docs", "answer_unknown"])
graph = builder.add_edge("answer_with_docs", END).add_edge("answer_unknown", END).compile()
for question in QUESTIONS:
    result = graph.invoke({"question": question})
    print(question, "→", router(result), "→", result["answer"])

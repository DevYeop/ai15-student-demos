"""분기 그래프: 질문 종류에 따라 서로 다른 노드로 가요."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


# 1) 상태 정의: 그래프 안에서 주고받는 값이에요.
class State(TypedDict):
    question: str
    answer: str


# 2) 판단: 질문에 "코드"라는 글자가 있는지 if로 확인해요.
def route(state: State):
    if "코드" in state["question"]:
        return "coding"
    return "general"


# 3) 답변 노드: 갈래마다 정해진 문장을 답으로 돌려줘요.
def general(state: State):
    return {"answer": "[general 노드] 일반 질문이네요. 쉬운 말로 설명할게요."}


def coding(state: State):
    return {"answer": "[coding 노드] 코드 질문이네요. 코드 예시를 준비할게요."}


# 4) 그래프 연결: 판단 결과에 맞는 노드 하나만 지나가요.
graph = StateGraph(State)
graph.add_node("general", general)
graph.add_node("coding", coding)
graph.add_conditional_edges(START, route, ["general", "coding"])
graph.add_edge("general", END)
graph.add_edge("coding", END)
app = graph.compile()

# 5) 실행: 질문 두 개를 넣고 어느 노드를 지났는지 확인해요.
for question in ["Python으로 CSV 읽는 코드를 보여줘.", "가상환경은 왜 쓰나요?"]:
    result = app.invoke({"question": question})
    print(f"질문: {question}")
    print(result["answer"])

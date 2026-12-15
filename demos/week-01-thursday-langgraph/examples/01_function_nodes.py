from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# 1) State: 노드끼리 주고받는 값
class State(TypedDict):
    question: str
    answer: str
    count: int

# {"question": "안녕하세요", "answer": "", "count": 0}

# 2) 노드: 평범한 함수
def node_a(state: State):
    return {"answer": state["question"] + " 처리 완료"}

def node_b(state: State):
    return {"count": state["count"] + 1}

# 3) 그래프 연결: START → node_a → node_b → END
builder = StateGraph(State)

builder.add_node("node_a", node_a)
builder.add_node("node_b", node_b) # 노드 등록

builder.add_edge(START, "node_a") # 그래서 등록한 노드를 어느 순서로
builder.add_edge("node_a", "node_b")
builder.add_edge("node_b", END)

# 4) 실행
graph = builder.compile()

# 🦁 설명포인트 : state 전달
result = graph.invoke({"question": "안녕하세요", "answer": "", "count": 0})
print(result)

# {'question': '안녕하세요', 'answer': '안녕하세요 처리 완료', 'count': 1}

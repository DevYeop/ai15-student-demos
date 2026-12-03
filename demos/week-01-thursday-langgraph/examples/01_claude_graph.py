"""노드 하나짜리 그래프: 질문을 받아 AI 모델이 답해요."""

import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph

# 준비: 데모 폴더의 .env에서 API 키를 읽고 모델을 만들어요.
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)
KEY = "ANTHROPIC_API_KEY"
if not os.getenv(KEY):
    raise SystemExit(f"이 폴더의 .env에 {KEY}를 넣어 주세요.")
model = ChatAnthropic(model="claude-haiku-4-5")


# 1) 상태 정의: 그래프 안에서 주고받는 값이에요.
class State(TypedDict):
    question: str
    answer: str


# 2) 노드: 질문을 모델에게 보내고 답을 상태에 담아요.
def answer(state: State):
    return {"answer": model.invoke(state["question"]).text}


# 3) 그래프 연결: START → answer → END 순서로 이어요.
graph = StateGraph(State)
graph.add_node("answer", answer)
graph.add_edge(START, "answer")
graph.add_edge("answer", END)
app = graph.compile()

# 4) 실행: 질문 하나를 넣고 답을 출력해요.
result = app.invoke({"question": "파이썬 가상환경은 왜 쓰는지 두 문장으로 쉽게 설명해 줘."})
print(result["answer"])

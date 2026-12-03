"""분기 그래프: 질문 종류에 따라 서로 다른 노드로 가요."""

import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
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
    topic: str
    answer: str


# 2) 판단: Claude가 질문을 분류해 topic에 담고, route가 그 값을 읽어요.
def classify(state: State):
    prompt = "코드를 요청하는 질문이면 coding, 아니면 general이라고 한 단어만 답해.\n질문: "
    topic = model.invoke(prompt + state["question"]).text.strip().lower()
    return {"topic": topic if topic in ("general", "coding") else "general"}


def route(state: State):
    return state["topic"]


# 2) 답변 노드: 갈래마다 자기 파이프라인(질문 틀 | 모델 | 글자 꺼내기)을 실행해요.
prompt = ChatPromptTemplate.from_messages([("system", "짧고 쉽게 답해."), ("human", "{question}")])


def general(state: State):
    if not os.getenv("OPENAI_API_KEY"):
        return {"answer": "[general 노드] 이 폴더의 .env에 OPENAI_API_KEY를 넣어 주세요."}
    chain = prompt | ChatOpenAI(model="gpt-4.1-mini") | StrOutputParser()
    return {"answer": "[general 노드 · gpt-4.1-mini]\n" + chain.invoke(state)}


def coding(state: State):
    chain = prompt | ChatAnthropic(model="claude-haiku-4-5") | StrOutputParser()
    return {"answer": "[coding 노드 · claude-haiku-4-5]\n" + chain.invoke(state)}


# 3) 그래프 연결: 판단 결과에 맞는 노드 하나만 지나가요.
graph = StateGraph(State)
graph.add_node("classify", classify)
graph.add_node("general", general)
graph.add_node("coding", coding)
graph.add_edge(START, "classify")
graph.add_conditional_edges("classify", route, ["general", "coding"])
graph.add_edge("general", END)
graph.add_edge("coding", END)
app = graph.compile()

# 4) 실행: 질문 두 개를 넣고 어느 노드를 지났는지 확인해요.
for question in ["Python으로 CSV 읽는 코드를 보여줘.", "가상환경은 왜 쓰나요?"]:
    result = app.invoke({"question": question})
    print(f"질문: {question}")
    print(result["answer"])

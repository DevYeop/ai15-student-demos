from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from common import PRIVATE_ID, embed, open_postgres, rerank, terms, vector_literal

SEARCH_SQL = Path(__file__).with_name("03_search.sql").read_text(encoding="utf-8")
APPROVED = {
    "8:8": "이물질이 섞이지 않게 모아 지자체 또는 민간 재활용사업자가 마련한 수거장소, 전용수거함 등에 배출",
    PRIVATE_ID: "실습실에서 사용한 식용유는 식힌 뒤 밀폐 용기에 담아 준비실 A의 녹색 전용수거함에 넣어요.",
}
NEEDED = {
    "8:8": ("수거장소", "전용수거함"),
    PRIVATE_ID: ("준비실 A", "전용수거함"),
}


class State(TypedDict, total=False):
    question: str
    role: str
    candidates: list[dict]
    fused: list[dict]
    eligible: list[dict]
    ranked: list[dict]
    drafted: bool
    answer: str
    citation: str
    evaluation: dict[str, bool]


def search(state):
    question = state["question"]
    query, = embed([f"query: {question}"])
    params = {"role": state["role"], "terms": terms(question), "query": vector_literal(query)}
    with open_postgres() as db:
        candidates = db.execute(SEARCH_SQL, params).fetchall()
    return {"candidates": candidates, "fused": candidates[:8]}


def qualify(state):
    # ponytail: 수업 질문의 범위만 문자열로 판정합니다. 다양한 질문에는 별도 평가가 필요합니다.
    question = state["question"]
    supported = ("식용유" in question and any(word in question for word in ("어디", "버려", "배출"))
                 and not any(word in question for word in ("아파트", "몇 동", "주소", "시간")))
    permitted_sources = (PRIVATE_ID,) if "실습실" in question else APPROVED
    eligible = [row for row in state["fused"]
                if supported and row["id"] in permitted_sources and APPROVED[row["id"]] in row["body"]]
    return {"eligible": eligible}


def rank(state):
    candidates = state["fused"]
    pairs = [(state["question"], row["body"]) for row in candidates]
    scores = zip(candidates, rerank(pairs), strict=True)
    scored = [dict(row, bge=float(score)) for row, score in scores]
    ranked = sorted(scored, key=lambda row: (-row["bge"], row["id"]))
    return {"ranked": ranked[:3]}


def answer_source(state):
    eligible = {row["id"] for row in state["eligible"]}
    return next((row for row in state.get("ranked", []) if row["id"] in eligible), None)


def draft(state):
    # 수업용 고정 초안입니다. 실제 답변 생성 API는 호출하지 않습니다.
    source = answer_source(state)
    citation = f"공개 PDF {source['pages']}쪽" if source["pages"] else "[가상] AI 실습실 공지"
    return {"drafted": True, "answer": APPROVED[source["id"]], "citation": citation}


def evaluate(state):
    source = answer_source(state)
    answer = state.get("answer", "")
    checks = {
        "청크 관련성": source is not None,
        "근거 충실도": bool(source and answer and answer in source["body"]),
        "답변 충족도": bool(source and all(word in answer for word in NEEDED[source["id"]])),
    }
    return {"evaluation": checks}


def hold(_state):
    return {"answer": "질문에 답할 근거를 찾지 못했어요.", "citation": ""}


graph = StateGraph(State)
for node in (search, qualify, rank, draft, evaluate, hold):
    graph.add_node(node.__name__, node)
graph.add_edge(START, "search")
graph.add_edge("search", "qualify")
graph.add_conditional_edges("qualify", lambda s: "rank" if s["eligible"] else "hold", ["rank", "hold"])
graph.add_conditional_edges("rank", lambda s: "draft" if answer_source(s) else "hold", ["draft", "hold"])
graph.add_edge("draft", "evaluate")
graph.add_conditional_edges("evaluate", lambda s: END if all(s["evaluation"].values()) else "hold", [END, "hold"])
graph.add_edge("hold", END)
app = graph.compile()

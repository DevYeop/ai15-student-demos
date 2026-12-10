from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from common import GUIDE_ID, GUIDE_QUESTION, PAYROLL_QUESTION, embed, open_postgres, rerank, terms, vector_literal

SEARCH_SQL = Path(__file__).with_name("03_search.sql").read_text(encoding="utf-8")
SOURCE_BY_QUESTION = {GUIDE_QUESTION: GUIDE_ID, PAYROLL_QUESTION: "salary:1"}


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
    params = {"role": state["role"], "terms": terms(question), "query": vector_literal(query)}  # 서버가 확인한 역할입니다.
    with open_postgres() as db:
        candidates = db.execute(SEARCH_SQL, params).fetchall()
    return {"candidates": candidates, "fused": candidates[:8]}


def qualify(state):
    # ponytail: 수업 질문의 범위만 문자열로 판정합니다. 다양한 질문에는 별도 평가가 필요합니다.
    source_id = SOURCE_BY_QUESTION.get(state["question"])
    eligible = [row for row in state["fused"] if row["id"] == source_id]
    return {"eligible": eligible}


def rank(state):
    candidates = state["fused"]
    # BGE는 RRF 후보의 순위 대신 질문과 각 청크 본문을 읽고 점수를 매깁니다.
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
    return {"drafted": True, "answer": source["body"], "citation": source["title"]}


def evaluate(state):
    source = answer_source(state)
    answer = state.get("answer", "")
    checks = {
        "청크 관련성": source is not None,
        "근거 충실도": bool(source and answer and answer in source["body"]),
        "답변 충족도": bool(source and source["id"] == SOURCE_BY_QUESTION.get(state["question"])),
    }
    return {"evaluation": checks}


def hold(_state):
    return {"answer": "질문에 답할 근거를 찾지 못했어요.", "citation": ""}


graph = StateGraph(State)
for node in (search, qualify, rank, draft, evaluate, hold):
    graph.add_node(node.__name__, node)
graph.add_edge(START, "search")
graph.add_edge("search", "qualify")
# 질문에 답할 청크가 검색 후보에 있을 때만 BGE로 다시 채점합니다.
graph.add_conditional_edges("qualify", lambda s: "rank" if s["eligible"] else "hold", ["rank", "hold"])
graph.add_conditional_edges("rank", lambda s: "draft" if answer_source(s) else "hold", ["draft", "hold"])
graph.add_edge("draft", "evaluate")
graph.add_conditional_edges("evaluate", lambda s: END if all(s["evaluation"].values()) else "hold", [END, "hold"])
graph.add_edge("hold", END)
app = graph.compile()


if __name__ == "__main__":
    from payroll_runtime import start_runtime

    start_runtime()  # Streamlit과 같은 로컬 DB에 연봉표와 벡터를 준비합니다.
    print(PAYROLL_QUESTION)
    # 콘솔 시연에 쓸 역할입니다. Streamlit에서는 서버가 로그인 세션에서 읽습니다.
    for role, label in [("employee", "일반 직원"), ("hr", "인사팀")]:
        result = app.invoke({"question": PAYROLL_QUESTION, "role": role})
        print(f"\n[{label}]")
        print("RRF 후보:", ", ".join(row["id"] for row in result["fused"]) or "없음")
        ranked = result.get("ranked", [])
        print("BGE 상위 후보:", ", ".join(row["id"] for row in ranked) or "근거 부족으로 생략")
        print("답변:", result["answer"])
        if result["citation"]:
            print("근거:", result["citation"])

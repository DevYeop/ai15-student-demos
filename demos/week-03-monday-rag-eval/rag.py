"""권한으로 거른 청크에서 검색하고, 답변을 평가합니다."""

from collections import defaultdict
from pathlib import Path
import re
import sqlite3
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from rank_bm25 import BM25Plus
import sqlite_vec

MODEL_DIR = Path(__file__).resolve().parents[1] / "week-02-tuesday-pdf-rag"
sys.path.insert(0, str(MODEL_DIR))
from models import embed, rerank

MAX_ATTEMPTS = 3
HOLD = "질문에 답할 근거를 찾지 못했어요."


def open_db(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.enable_load_extension(True)
    try:
        sqlite_vec.load(db)
    finally:
        db.enable_load_extension(False)
    db.execute("""CREATE TABLE IF NOT EXISTS chunks (
        id TEXT PRIMARY KEY, filename TEXT, location TEXT,
        audience TEXT CHECK (audience IN ('public', 'hr')), body TEXT, vector BLOB
    )""")
    return db


def tokens(text):
    letters = "".join(re.findall(r"[가-힣a-z0-9]+", text.lower()))
    return [letters[i:i + 2] for i in range(len(letters) - 1)] or list(letters)


def rrf(*rankings):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, key in enumerate(ranking, 1):
            scores[key] += 1 / (60 + rank)
    return sorted(scores, key=lambda key: (-scores[key], key))[:8]


def retrieve(db, role, query, embed_query=embed, rerank_pairs=rerank):
    # 문서에는 passage:, 질문에는 query:. 둘 다 같은 E5 모델입니다.
    vector, = embed_query([f"query: {query}"])

    # ⭐⭐⭐ 이 쿼리 부분을 교안으로 시각화 했으니 참고.
    rows = db.execute("""
        SELECT id, filename, location, body, vec_distance_cosine(vector, ?) AS distance
        FROM chunks WHERE audience = 'public' OR (audience = 'hr' AND ? = 'hr')
        ORDER BY distance, id
    """, (vector, role)).fetchall()
    if not rows:
        return [], {"BM25": [], "벡터": [], "RRF": [], "BGE": []}

    # 벡터 검색과 BM25 모두 위에서 권한을 통과한 목록만 사용합니다.
    words = tokens(query)
    corpus = [tokens(row["body"]) for row in rows]
    scores = BM25Plus(corpus).get_scores(words) if any(corpus) else [0] * len(rows)
    hits = [(row["id"], score) for row, score, bag in zip(rows, scores, corpus, strict=True)
            if set(words).intersection(bag)]
    keyword = [key for key, _ in sorted(hits, key=lambda hit: (-hit[1], hit[0]))[:5]]
    semantic = [row["id"] for row in rows[:5]]
    fused = rrf(keyword, semantic)

    by_id = {row["id"]: dict(row) for row in rows}
    pairs = [(query, by_id[key]["body"]) for key in fused]
    reranked = sorted(zip(fused, rerank_pairs(pairs), strict=True), key=lambda hit: -hit[1])[:3]
    top = [by_id[key] for key, _ in reranked]
    return top, {"BM25": keyword, "벡터": semantic, "RRF": fused, "BGE": [row["id"] for row in top]}


class State(TypedDict, total=False):
    question: str
    role: str
    query: str
    attempt: int
    evidence: list[dict]
    trace: list[dict]
    draft: dict
    verdict: dict
    answer: str
    sources: list[dict]


def answer_graph(db, draft_answer, judge_answer):
    def search(state):
        evidence, ranks = retrieve(db, state["role"], state.get("query") or state["question"])
        return {"evidence": evidence, "trace": [*state.get("trace", []), {"검색 순위": ranks}]}

    def draft(state):
        result = draft_answer(state["question"], state["evidence"], state.get("verdict", {}))
        return {"draft": result, "attempt": state.get("attempt", 0) + 1}

    def evaluate(state):
        answer = state["draft"]
        by_id = {row["id"]: row for row in state["evidence"]}
        cited = set(answer["citations"])
        valid = bool(answer["answer"].strip() and cited and cited <= by_id.keys())
        sources = [row for row in state["evidence"] if row["id"] in cited] if valid else []
        verdict = judge_answer(state["question"], state["evidence"], answer, sources)
        passed = bool(valid and verdict["relevant"] and verdict["grounded"] and verdict["answers_question"])
        return {
            "verdict": dict(verdict, passed=passed),
            "answer": answer["answer"] if passed else "",
            "sources": sources if passed else [],
            "trace": [*state["trace"], {"시도": state["attempt"], "평가": passed,
                                      "청크 관련성": verdict["relevant"], "근거": valid and verdict["grounded"],
                                      "질문 충족": verdict["answers_question"]}],
        }

    def route(state):
        if state["verdict"]["passed"]:
            return END
        if state["attempt"] >= MAX_ATTEMPTS:
            return "hold"
        return "rewrite" if not state["verdict"]["relevant"] else "draft"

    def rewrite(state):
        query = state["verdict"]["search_query"].strip() or state["question"]
        return {"query": query}

    def hold(_state):
        return {"answer": HOLD, "sources": []}

    flow = StateGraph(State)
    for node in (search, draft, evaluate, rewrite, hold):
        flow.add_node(node.__name__, node)
    flow.add_edge(START, "search")
    flow.add_conditional_edges("search", lambda s: "draft" if s["evidence"] else "hold", ["draft", "hold"])
    flow.add_edge("draft", "evaluate")
    flow.add_conditional_edges("evaluate", route, [END, "hold", "rewrite", "draft"])
    flow.add_edge("rewrite", "search")
    flow.add_edge("hold", END)
    return flow.compile()

from examples.step_03_bm25 import QUESTION
from examples.step_05_rrf import hybrid_search
from models import rerank
from read_pdf import read_chunks

candidate_count = 8  # 혼합 검색에서 BGE에 보낼 청크 수입니다.
chunks = read_chunks()
print(f"질문 · {QUESTION}", flush=True)
_, _, hybrid_ids, _ = hybrid_search(chunks, QUESTION)
candidates = hybrid_ids[:candidate_count]

# 같은 질문을 각 후보의 본문과 한 쌍으로 만들어 BGE에 보냅니다.
pairs = [(QUESTION, chunks[chunk_id]["text"]) for chunk_id in candidates]
scores = dict(zip(candidates, rerank(pairs), strict=True))
reranked = sorted(candidates, key=scores.get, reverse=True)  # BGE 점수가 큰 후보부터 봅니다.

print("청크 · 혼합 순위 → 재정렬 순위 · BGE 점수")
for before, chunk_id in enumerate(candidates, start=1):
    after = reranked.index(chunk_id) + 1
    print(f"{chunk_id} · {before} → {after} · {scores[chunk_id]:.3f}")

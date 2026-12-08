from examples.basics.step_03_search import QUESTION, TOP_K, search
from models import rerank

candidates = search(QUESTION, TOP_K)  # 03과 같은 개수의 후보를 가져옵니다.
# 질문과 후보의 원문을 함께 읽혀, 같은 후보만 다시 점수 매깁니다.
pairs = [(QUESTION, row[1]) for row in candidates]
scores = rerank(pairs)
ranked = sorted(zip(candidates, scores, strict=True), key=lambda item: item[1], reverse=True)

print("검색 순서:", " → ".join(row[0] for row in candidates))
print("리랭크 순서:", " → ".join(row[0] for row, score in ranked))

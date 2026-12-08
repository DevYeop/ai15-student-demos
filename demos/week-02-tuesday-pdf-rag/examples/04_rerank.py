from importlib import import_module

if not __package__:
    import _paths  # 파일을 직접 실행할 때 공통 모듈의 위치를 잡습니다.

from models import rerank

# 이름이 숫자로 시작하는 파일은 모듈 이름을 문자열로 넘겨 불러옵니다.
search_example = import_module("examples.03_search")
question = search_example.QUESTION
candidates = search_example.search(question)
# 벡터 검색은 질문과 원문의 벡터를 비교해 후보를 고릅니다.
# BGE는 질문과 후보 원문을 한 쌍으로 읽고 관련성 점수를 매깁니다.
pairs = [(question, row[1]) for row in candidates]
scores = rerank(pairs)
ranked = sorted(zip(candidates, scores, strict=True), key=lambda item: item[1], reverse=True)

print("검색 순서:", " → ".join(row[0] for row in candidates))
print("리랭크 순서:", " → ".join(row[0] for row, score in ranked))

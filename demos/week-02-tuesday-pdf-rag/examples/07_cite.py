from importlib import import_module

if not __package__:
    import _paths  # 파일을 직접 실행할 때 03번 예제의 위치를 잡습니다.

# 이름이 숫자로 시작하는 파일은 모듈 이름을 문자열로 넘겨 불러옵니다.
search_example = import_module("examples.03_search")
# 출처를 붙이는 연습이므로 검색 1위 청크 하나를 사용합니다.
chunk_id, text, pages, _ = search_example.search(search_example.QUESTION, k=1)[0]
# 표의 품목명 뒤에 있는 배출 요령을 그대로 가져옵니다.
answer = text.split(" - ", 1)[-1]
print(f"{answer}\n출처: recycling.pdf {pages}쪽 · 청크 {chunk_id}")

from examples.step_03_bm25 import keyword_search
from read_pdf import read_chunks

questions = [
    "안녕하세요",
    "우유팩 전용수거함이 없으면 어디에 넣나요?",
    "우유팩과 폐식용유의 배출법을 비교해 주세요.",
]

print("Adaptive-RAG 입문 · 세 질문에 맞춰 적어 둔 규칙으로 검색 전에 경로를 고릅니다.")
print("논문에서는 학습한 분류기가 질문 난이도를 보고 경로를 고릅니다.")
chunks = None
for question in questions:
    print(f"\n질문 · {question}")
    if question == "안녕하세요":
        print("경로 · 검색 0회 · 안녕하세요!")  # 인사는 PDF 규정을 찾을 필요가 없습니다.
        continue

    if "비교" in question:
        # 두 품목의 배출 근거가 모두 필요하므로 검색어를 품목별로 나눕니다.
        queries = ["우유팩 종이팩 전용수거함 배출", "폐식용유 튀김 기름 수거장소 배출"]
    else:
        queries = [question]  # 품목 하나면 질문을 그대로 검색합니다.

    print(f"경로 · 검색 {len(queries)}회")
    if chunks is None:
        chunks = read_chunks()
    for query in queries:
        matches = keyword_search(chunks, query)
        if not matches:
            print(f"{query} · 검색 결과 없음")
            continue
        chunk_id, _ = matches[0]
        pages = ", ".join(map(str, chunks[chunk_id]["pages"]))
        print(f"{query} · BM25 1위 {chunk_id} · PDF {pages}쪽")

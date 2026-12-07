from search_pdf import retrieve

# 새 검색어와 답에 필요한 청크 ID는 사람이 미리 골랐습니다.
cases = [
    (
        "튀김하고 남은 기름은 어디에 가져가요?",
        "폐식용유 튀김 기름 지자체 민간 수거장소 전용수거함 배출",
        "8:8",
    ),
    (
        "우리 아파트 우유팩 수거함은 몇 동 앞에 있어요?",
        "아파트 종이팩 우유팩 전용수거함 설치 위치 몇 동 앞",
        None,  # 이 PDF에는 해당 아파트의 동별 수거함 위치가 없습니다.
    ),
]

print("검색은 실제 실행합니다. 새 검색어와 답에 필요한 청크 판단은 교육용으로 준비했습니다.")
for question, retry_query, support_id in cases:
    print(f"\n원래 질문 · {question}", flush=True)
    # 첫 검색어와 새 검색어를 차례로 씁니다. 재정렬에는 계속 원래 질문을 씁니다.
    queries = [question]
    retry_query = retry_query.strip()
    if retry_query and retry_query != question:
        queries.append(retry_query)
    for attempt, query in enumerate(queries, start=1):
        print(f"{attempt}차 검색어 · {query}", flush=True)
        ranking = retrieve(query, question=question)
        selected = ranking["rerank"][:3]
        print("재정렬 상위 3개 ·", ", ".join(selected))
        if support_id in selected:  # 수업에서 확인한 근거가 상위 3개에 들어오면 멈춥니다.
            for page, text in ranking["chunks"][support_id]["sources"].items():
                print(f"근거 찾음 · PDF {page}쪽 · {text}")
            break
    else:  # 실행한 검색에서 근거를 찾아 중간에 멈춘 적이 없으면 보류합니다.
        print("답변 보류 · 확인한 자료에서 장소를 찾지 못했습니다.")

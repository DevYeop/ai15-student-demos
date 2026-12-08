# PDF RAG 5단계

[실습 준비](../../README.md#준비)를 마친 뒤 `demos/week-02-tuesday-pdf-rag`에서 실행합니다. 질문은 “튀김하고 남은 식용유는 어디에 버려요?”입니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_01_chunk
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_02_store
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_03_search
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_04_rerank
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_05_check
```

| 단계 | 확인할 출력 |
|---|---|
| [01 청크·임베딩](step_01_chunk.py) | PDF 8쪽 폐식용유 청크와 벡터 숫자 384개 |
| [02 벡터 DB 저장](step_02_store.py) | `basics-vectors.sqlite3`에 청크 43개 저장 |
| [03 벡터 검색과 원문 보기](step_03_search.py) | 상위 `TOP_K`개 청크의 순위·쪽·거리·원문. `1`과 `3`으로 바꿔 비교 |
| [04 리랭크](step_04_rerank.py) | 03에서 선택한 같은 후보들의 순서 전후 비교 |
| [05 Self-RAG 답변 점검](step_05_check.py) | 근거 있음, 질문에 답하지 못함, 재검색 또는 보류 |

01~03은 직접 따라 합니다. 04~05는 강사 시연용입니다. 05의 두 결과는 실습용 모의 판정입니다. API 키는 필요 없습니다.

## 선택 · 출처 달기

[07번](step_07_cite.py)은 검색 1위 청크의 배출 요령과 `recycling.pdf 8쪽`을 함께 출력합니다. 02에서 만든 DB를 사용합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_07_cite
```

## 선택 · LangGraph 분기

[06번](step_06_langgraph.py)은 문서 한 줄을 찾고 초안을 만든 뒤 검사 결과에 따라 답변하거나 보류합니다. 일반 배출 질문에는 장소 종류를 안내하고, 아파트 수거함 위치 질문에는 “자료에 없어요.”라고 답합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install langgraph==1.2.25
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_06_langgraph
```

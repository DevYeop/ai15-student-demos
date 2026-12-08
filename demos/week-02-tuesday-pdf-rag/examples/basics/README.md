# PDF RAG 5단계

[실습 준비](../../README.md#준비)를 마친 뒤 `demos/week-02-tuesday-pdf-rag`에서 실행합니다. 같은 PDF와 우유팩 질문을 사용합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_01_chunk
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_02_store
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_03_search
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_04_rerank
.\.venv\Scripts\python.exe -X utf8 -B -m examples.basics.step_05_check
```

| 단계 | 확인할 출력 |
|---|---|
| [01 청크·임베딩](step_01_chunk.py) | PDF 1쪽 종이팩 청크와 벡터 숫자 384개 |
| [02 벡터 DB 저장](step_02_store.py) | `basics-vectors.sqlite3`에 청크 43개 저장 |
| [03 벡터 검색](step_03_search.py) | 02에서 저장한 DB의 상위 3개 청크와 코사인 거리 |
| [04 리랭크](step_04_rerank.py) | 같은 후보 3개의 순서 전후 비교 |
| [05 Self-RAG 답변 점검](step_05_check.py) | 근거 있음, 질문에 답하지 못함, 재검색 또는 보류 |

01~03은 직접 따라 합니다. 04~05는 강사 시연용입니다. 05의 두 결과는 실습용 모의 판정입니다. API 키는 필요 없습니다.

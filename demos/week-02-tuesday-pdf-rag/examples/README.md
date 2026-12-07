# PDF RAG를 한 단계씩 실행하기

[실습 준비](../README.md#준비)를 마친 뒤 터미널을 `demos/week-02-tuesday-pdf-rag`에 두세요. 공식 PDF 파일 이름은 `recycling.pdf`입니다. `-m examples.파일이름`은 현재 폴더에서 예제를 찾아 실행합니다. 각 파일은 따로 실행할 수 있습니다.

- 공통으로 Python 3.13 가상환경과 `requirements.txt`의 패키지, 공식 PDF를 씁니다.
- 01~03·08·10·11은 Python에서 실행합니다. 04·05는 로컬 E5를, 06·07·09는 로컬 E5와 BGE를 실행합니다. 모델 예제에는 Node.js 24와 `npm.cmd ci`로 설치한 패키지도 필요합니다. 처음 쓰는 모델 파일은 `.models/`에 내려받고 다음 실행에서 재사용합니다.
- API 키는 어느 예제에도 필요 없습니다. 07의 답변, 08의 답변과 판정, 09의 새 검색어와 근거 선택은 사람이 수업용으로 준비했습니다. 10의 초안과 검사 조건, 11의 경로 분류 규칙도 수업용으로 정해 두었습니다. PDF 원문과 검색 결과는 실제 실행에서 가져옵니다.

## 실행 명령

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_01_read_page
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_02_make_chunk
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_03_bm25
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_04_vector_search
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_05_rrf
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_06_rerank
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_07_answer_input
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_08_check_answer
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_09_retry_search
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_10_self_rag
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_11_adaptive_rag
```

## 출력에서 확인할 것

각 단계의 기본 출력을 먼저 보고, 한 줄을 바꿔 다시 실행하세요. 다음 단계로 넘어가기 전에 바꾼 줄을 원래대로 돌려놓으세요. 04~06은 03에 적힌 기본 질문을 함께 씁니다.

| 예제 | 기본 출력과 읽을 코드 | 바꿔 볼 한 줄 |
|---|---|---|
| [01 PDF 한 쪽 읽기](step_01_read_page.py) | `page_number - 1`로 한 쪽을 골라 `extract_text()`로 읽습니다. `전체 8쪽 중 8쪽 · 907자` 다음에 `기타 재활용가능자원`이 나옵니다. | `page_number`를 `1`로 바꿔 첫 쪽을 봅니다. |
| [02 표 한 행을 청크로 만들기](step_02_make_chunk.py) | `source_text`가 한 행의 품목과 배출요령을 묶습니다. `청크 1:2 · PDF 1쪽`과 종이팩 배출요령이 나옵니다. `pages`에 원문 쪽을 담습니다. | `row_number`를 `1`로 바꿔 같은 쪽의 골판지류를 봅니다. |
| [03 BM25 키워드 검색](step_03_bm25.py) | `bigrams()`가 공백과 문장부호를 뺀 글을 두 글자씩 겹쳐 자릅니다. `종이`, `이팩`, `팩전`으로 시작하고, `get_scores()`로 매긴 1위는 `1:2`의 `31.246`입니다. | `QUESTION`을 `폐식용유는 어디에 배출하나요?`로 바꿔 토큰과 1위를 봅니다. |
| [04 E5 벡터 검색](step_04_vector_search.py) | `embed()`가 질문과 청크를 벡터로 바꿉니다. SQL의 `vec_distance_cosine`으로 가까운 순서대로 `1:2`, `6:1`, `1:5`가 나옵니다. 1위의 거리는 `0.094`입니다. | `question = QUESTION`의 오른쪽을 `"폐식용유는 어디에 배출하나요?"`로 바꿔 1위를 봅니다. |
| [05 RRF로 순위 합치기](step_05_rrf.py) | BM25와 E5의 순위에 각각 `1 / (RRF_K + rank)`를 매겨 더합니다. 양쪽 모두 1위였던 `1:2`가 `0.032787`로 혼합 1위입니다. | `RRF_K`를 `10`으로 바꿔 혼합 점수와 순위를 봅니다. |
| [06 BGE로 재정렬하기](step_06_rerank.py) | `pairs`에 같은 질문과 후보 본문을 짝지어 담습니다. `rerank()`에 혼합 상위 8개를 보내면 같은 후보 `5:2`가 6위에서 3위로 올라옵니다. | `candidate_count`를 `4`로 바꿔 BGE에 들어가는 청크와 출력 행 수를 봅니다. |
| [07 답변 입력과 출처 만들기](step_07_answer_input.py) | `selected`가 재정렬 상위 3개인 `1:2`, `6:1`, `5:2`를 고릅니다. `prompt`에 원래 질문과 청크별 PDF 쪽·원문이 들어갑니다. 모의 `claims`에 `chunk_id`가 `1:2`, `pages`가 `[1]`로 나옵니다. | `top_k`를 `1`로 바꿔 프롬프트에 원문이 몇 개 들어가는지 셉니다. |
| [08 근거 충실도와 답변 관련성·유용성 검사 (Answer Relevance)](step_08_check_answer.py) | 근거 충실도에는 **인용 원문과 초안**을 줍니다. 우유팩을 헹구라는 안내는 1쪽에 있어 `True`입니다. 답변 관련성·유용성에는 **원래 질문과 같은 초안**을 줍니다. 전용수거함이 없을 때 배출 장소가 빠져 `False`입니다. | `cited_page`를 `2`로 바꿔 인용 쪽 검사와 근거 충실도가 어떻게 나오는지 봅니다. |
| [09 새 검색어로 한 번 더 찾기](step_09_retry_search.py) | `queries`에 새 검색어를 한 번만 더 담고 BGE에는 계속 원래 질문을 줍니다. `폐식용유`로 바꿔 검색하면 8쪽의 `8:8`을 찾고 아파트 수거함 위치는 두 번 검색 뒤 보류합니다. | 첫 사례의 새 검색어 줄을 `""`로 바꿔 2차 검색이 생기는지 봅니다. |
| [10 Self-RAG 입문](step_10_self_rag.py) | 세척 안내는 PDF 1쪽에 있지만 배출 장소는 초안에 없습니다. `근거 충실도 · True`, `답변 관련성·유용성 · False`, `다음 행동 · 재검색`이 나옵니다. | `retry_query`를 `""`로 바꿔 `답변 보류`를 확인합니다. |
| [11 Adaptive-RAG 입문](step_11_adaptive_rag.py) | 질문을 보고 검색 전에 경로를 고릅니다. 인사는 0회, 우유팩 규정은 1회, 우유팩과 폐식용유 비교는 2회 검색합니다. 비교 결과에 `1:2`와 `8:8`이 나옵니다. | 세 번째 질문에서 `비교해`를 `알려`로 바꿔 고정된 분류 규칙이 어떤 경로를 고르는지 봅니다. |

09에서 검색어를 바꾼 뒤에도 답변을 만들고 관련성을 검사할 때는 08에서처럼 원래 질문을 씁니다. 전체 흐름을 한 번에 보려면 [PDF 읽기와 청크 만들기](../read_pdf.py), [검색과 재정렬](../search_pdf.py), [출처를 붙여 답변하고 검사하기](../answer_pdf.py)를 열어 보세요. [전체 실행 명령](../README.md#출처를-붙여-답변하고-검사하기)에서 `--offline`을 쓰면 실제 검색과 모의 답변을 함께 볼 수 있습니다.

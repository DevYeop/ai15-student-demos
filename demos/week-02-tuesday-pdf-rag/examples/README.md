# PDF RAG 심화 예제

**[입문 5단계](basics/README.md)**를 먼저 실행하세요. 아래는 심화 실습용입니다.

[실습 준비](../README.md#준비)를 마친 뒤 터미널을 `demos/week-02-tuesday-pdf-rag`에 두세요. 공식 PDF 파일 이름은 `recycling.pdf`입니다. `-m examples.파일이름`은 현재 폴더에서 예제를 찾아 실행합니다. 각 파일은 따로 실행할 수 있습니다.

- 공통으로 Python 3.13 가상환경과 `requirements.txt`의 패키지, 공식 PDF를 씁니다.
- 교육생이 실행하는 필수 예제 01·02·08은 Python에서 실행합니다. 강사의 검색 시연과 선택 예제 04~07·09는 로컬 검색 모델을 씁니다. 모델을 실행하려면 Node.js 24와 `npm.cmd ci`로 설치한 패키지가 필요합니다. 모델 파일은 처음에 `.models/`에 내려받습니다.
- API 키는 어느 예제에도 필요 없습니다. PDF 읽기와 검색은 실제로 실행합니다. 07의 답변, 08의 인용 원문 발췌와 초안·판정, 09의 새 검색어와 근거 선택은 코드에 미리 적어 두었습니다.

## 이전 교안의 PDF 읽기와 답변 검사

오늘 질문은 “종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?”입니다.

```powershell
# 교육생이 실행합니다.
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_01_read_page
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_02_make_chunk
# 강사가 한 번 실행합니다.
.\.venv\Scripts\python.exe -X utf8 search_pdf.py
# 교육생이 실행합니다.
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_08_check_answer
```

| 순서 | 확인할 것 |
|---|---|
| [01 PDF 한 쪽 읽기](step_01_read_page.py) | `page_number - 1`로 PDF 1쪽을 고릅니다. `전체 8쪽 중 1쪽`과 그 쪽의 앞 8줄이 나옵니다. |
| [02 종이팩 행을 청크로 만들기](step_02_make_chunk.py) | 한 행에서 품목과 배출요령을 `chunk_text`에 묶습니다. `청크 1:2 · PDF 1쪽`과 종이팩 배출요령이 나옵니다. |
| [강사 검색 시연](../search_pdf.py) | `재정렬 1위 원문`에 나온 PDF 1쪽에서 전용수거함이 없을 때 어디에 배출하는지 찾습니다. |
| [08 답변 검사 (Answer Relevance)](step_08_check_answer.py) | PDF 1쪽 발췌와 사람이 미리 적은 판정이 나옵니다. **인용 원문과 초안**을 비교하면 `근거 충실도 · True`, **원래 질문과 같은 초안**을 비교하면 `답변 관련성·유용성 · False`입니다. 두 판정의 이유를 설명해 보세요. |

## 선택 실습

필수 실습을 마친 뒤 검색 방법과 답변 코드가 궁금할 때 실행하세요.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_03_bm25
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_04_vector_search
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_05_rrf
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_06_rerank
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_07_answer_input
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_09_retry_search
```

각 단계의 기본 출력을 먼저 보고, 한 줄을 바꿔 다시 실행하세요. 다음 단계로 넘어가기 전에 바꾼 줄을 원래대로 돌려놓으세요. 04~06은 03에 적힌 기본 질문을 함께 씁니다.

| 예제 | 기본 출력과 읽을 코드 | 바꿔 볼 한 줄 |
|---|---|---|
| [03 BM25 키워드 검색](step_03_bm25.py) | `bigrams()`가 공백과 문장부호를 뺀 글을 두 글자씩 겹쳐 자릅니다. `종이`, `이팩`, `팩전`으로 시작하고, `get_scores()`로 매긴 1위는 `1:2`의 `31.246`입니다. | `QUESTION`을 `폐식용유는 어디에 배출하나요?`로 바꿔 토큰과 1위를 봅니다. |
| [04 E5 벡터 검색](step_04_vector_search.py) | `embed()`가 질문과 청크를 벡터로 바꿉니다. SQL의 `vec_distance_cosine`으로 가까운 순서대로 `1:2`, `6:1`, `1:5`가 나옵니다. 1위의 거리는 `0.094`입니다. | `question = QUESTION`의 오른쪽을 `"폐식용유는 어디에 배출하나요?"`로 바꿔 1위를 봅니다. |
| [05 RRF로 순위 합치기](step_05_rrf.py) | BM25와 E5의 순위에 각각 `1 / (RRF_K + rank)`를 매겨 더합니다. 양쪽 모두 1위였던 `1:2`가 `0.032787`로 혼합 1위입니다. | `RRF_K`를 `10`으로 바꿔 혼합 점수와 순위를 봅니다. |
| [06 BGE로 재정렬하기](step_06_rerank.py) | `pairs`에 같은 질문과 후보 본문을 짝지어 담습니다. `rerank()`에 혼합 상위 8개를 보내면 같은 후보 `5:2`가 6위에서 3위로 올라옵니다. | `candidate_count`를 `4`로 바꿔 BGE에 들어가는 청크와 출력 행 수를 봅니다. |
| [07 답변 입력과 출처 만들기](step_07_answer_input.py) | `selected`가 재정렬 상위 3개인 `1:2`, `6:1`, `5:2`를 고릅니다. `prompt`에 원래 질문과 청크별 PDF 쪽·원문이 들어갑니다. 모의 `claims`에 `chunk_id`가 `1:2`, `pages`가 `[1]`로 나옵니다. | `top_k`를 `1`로 바꿔 프롬프트에 원문이 몇 개 들어가는지 셉니다. |
| [09 새 검색어로 한 번 더 찾기](step_09_retry_search.py) | `queries`에 새 검색어를 한 번만 더 담고 BGE에는 계속 원래 질문을 줍니다. `폐식용유`로 바꿔 검색하면 8쪽의 `8:8`을 찾고 아파트 수거함 위치는 두 번 검색 뒤 보류합니다. | 첫 사례의 새 검색어 줄을 `""`로 바꿔 2차 검색이 생기는지 봅니다. |

09에서 검색어를 바꾼 뒤에도 답변을 만들고 관련성을 검사할 때는 08에서처럼 원래 질문을 씁니다. 전체 흐름을 한 번에 보려면 [PDF 읽기와 청크 만들기](../read_pdf.py), [검색과 재정렬](../search_pdf.py), [출처를 붙여 답변하고 검사하기](../answer_pdf.py)를 열어 보세요. [전체 실행 명령](../README.md#출처를-붙여-답변하고-검사하기)에서 `--offline`을 쓰면 실제 검색과 모의 답변을 함께 볼 수 있습니다.

## 다음 차시

두 예제는 수업용 조건으로 실행합니다. Python 설치와 공식 PDF가 필요합니다.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_10_self_rag
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_11_adaptive_rag
```

- [10 Self-RAG](step_10_self_rag.py)는 정해 둔 조건으로 모의 초안을 검사합니다. 세척 안내는 근거를 통과하고, 배출 장소가 빠져 답변 관련성·유용성은 실패합니다. `다음 행동 · 재검색`이 나오며 `retry_query`를 `""`로 바꾸면 답변을 보류합니다. 논문에서는 모델이 학습한 reflection tokens로 검색 필요성, 자료 관련성, 근거, 유용성을 나타냅니다. [Asai 외 · Self-RAG](https://arxiv.org/abs/2310.11511)
- [11 Adaptive-RAG](step_11_adaptive_rag.py)는 검색 전에 예제 규칙으로 경로를 고릅니다. 인사는 0회, 우유팩 규정은 1회, 두 품목 비교는 2회 검색합니다. 비교 결과에는 청크 `1:2`와 `8:8`이 나옵니다. 논문에서는 학습한 분류기가 질문 복잡도에 따라 경로를 고릅니다. [Jeong 외 · Adaptive-RAG](https://aclanthology.org/2024.naacl-long.389/)

# PDF에서 근거 찾기

2026년 12월 8일 화요일 실습입니다. 분리배출 기준표 한 파일에서 질문에 맞는 원문을 찾습니다. 키워드 검색과 의미 검색을 합친 순위와, 같은 후보를 모델로 다시 정렬한 순위를 비교합니다.

## 준비

Python 3.13과 Node.js 24를 사용합니다. 이 폴더에서 아래 명령을 실행하세요. Windows PowerShell 기준입니다.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
curl.exe -fL 'https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851' -o recycling.pdf
Get-FileHash recycling.pdf -Algorithm SHA256
```

PDF의 SHA-256은 `BF8ABF8D73F566D7E01AA3C4100EE8D5434E6F02F082B3B44AC96125BB4D57B2`입니다. 수업에서는 기후에너지환경부훈령 제18호(2026-01-01 시행) 별표 1을 사용합니다. [국가법령정보센터 · 훈령 본문](https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000272746) · [별표 1 PDF](https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851)

## 단계별 코드 실습

처음 실습하는 교육생은 [01~11 단계별 예제](examples/README.md)에서 한 파일씩 실행해 보세요. 01~09는 PDF 읽기부터 답변 검사와 재검색까지 이어집니다. 10·11은 Self-RAG와 Adaptive-RAG의 핵심 아이디어를 짧게 실습합니다. 예제는 모두 API 키 없이 실행합니다.

## 실행

```powershell
.\.venv\Scripts\python.exe -X utf8 read_pdf.py
.\.venv\Scripts\python.exe -X utf8 search_pdf.py
```

`read_pdf.py`는 PDF를 읽어 8쪽의 글자 수와 앞부분을 보여 줍니다. 검색할 때는 표의 행마다 품목명과 배출요령을 묶어 청크로 만들고 쪽 번호를 보존합니다. 페이지를 넘겨 이어지는 두 행은 연결합니다. 7쪽의 비고를 더해 43개 청크를 만듭니다. 이 추출 규칙은 실습 PDF의 표 구조에 맞춰 놓았습니다.

`search_pdf.py`는 이 순서로 실행합니다.

1. E5 임베딩으로 글을 벡터로 바꾸고 SQLite에 저장합니다. sqlite-vec의 코사인 거리로 의미가 가까운 청크를 찾습니다.
2. 두 글자씩 잘라 BM25로 키워드 순위를 만듭니다. RRF(`k=60`)로 두 순위를 합칩니다.
3. 혼합 순위 상위 8개를 같은 질문과 짝지어 BGE 모델에 넣습니다. 점수가 높은 순서로 정렬합니다.
4. 혼합 순위와 재정렬 순위, PDF 쪽, 원문 일부를 출력합니다. `ranking.json`에서 순위와 청크 전문을 볼 수 있습니다.

첫 검색에서는 Hugging Face에서 양자화 모델과 토크나이저 약 723 MB를 내려받아 `.models/`에 저장합니다. 다음 실행부터 같은 파일을 사용합니다. API 키가 필요 없고, PDF와 질문은 로컬에서 처리합니다. `models.py`가 입력을 준비하고 `infer.cjs`가 ONNX Runtime Web의 WASM으로 두 모델을 실행합니다.

## 바꿔보기

`search_pdf.py` 상단의 `QUESTION`을 바꾸고 다시 실행하세요. 재정렬 후 1위의 원문으로 질문에 답할 수 있는지 먼저 읽어보세요. 예를 들어 “우리 아파트 우유팩 수거함은 몇 동 앞에 있어요?”를 넣으면 배출 요령은 검색되지만 아파트 수거함의 위치는 문서에 없습니다.

모델 설명은 [intfloat · E5](https://huggingface.co/intfloat/multilingual-e5-small)와 [BAAI · BGE](https://huggingface.co/BAAI/bge-reranker-v2-m3)를 참고하세요. BGE 점수는 해당 모델에서 후보를 정렬하는 값입니다. 점수를 확률로 해석하거나 BM25 점수와 직접 비교하지 않습니다.

## 출처를 붙여 답변하고 검사하기

`answer_pdf.py`는 재정렬 상위 3개 청크에서 주장마다 PDF 쪽을 붙여 답변 초안을 만듭니다. 첫 번째 Claude 호출로 답변을 만든 뒤, 두 검사는 각각 별도 호출로 수행합니다.

- **근거 충실도**는 각 주장을 인용한 실제 쪽이 뒷받침하는지 판단합니다. 코드도 이번에 가져온 청크와 쪽 번호가 맞는지 검사합니다.
- **답변 관련성·유용성 검사 (Answer Relevance)**는 원래 질문과 초안을 보고 질문의 대상과 조건에 답했는지 판단합니다. 예를 들어 우유팩을 씻으라는 안내가 맞아도 전용수거함이 없을 때 어디로 가져갈지 빠지면 통과하지 못합니다.

두 검사를 통과하면 출처를 붙여 출력합니다. 한 검사라도 실패하면 검색어를 바꿔 한 번 더 검색하고, 원래 질문으로 답변을 다시 만든 뒤 두 검사를 반복합니다. 두 번째에도 부족하거나 쓸 수 있는 새 검색어가 없으면 답을 보류합니다.

```powershell
# API 키 없이 세 사례 실행
.\.venv\Scripts\python.exe -X utf8 answer_pdf.py --offline

# ANTHROPIC_API_KEY를 현재 셸 환경 변수에 연결한 뒤 실제 Claude 호출
.\.venv\Scripts\python.exe -X utf8 answer_pdf.py
```

**`--offline` 시연**은 PDF, E5, SQLite, BM25, RRF, BGE 검색을 실제로 실행합니다. 답변 초안, 두 검사 판정, 바꿀 검색어는 `offline_cases.py`에 준비한 모의 응답입니다. 폐식용유 재검색, 사실은 맞지만 질문에 답하지 못한 우유팩 초안, 아파트 수거함 위치 보류를 차례로 확인합니다.

**Claude API 모드**에서는 `answer_pdf.py` 상단의 `QUESTION`부터 바꿔 보세요. 실제 응답·평가 결과·재검색어는 달라질 수 있습니다. 이 예제의 판정은 모델 판단이며 사람의 원문 대조를 대신하지 않습니다. [Anthropic · 구조화 출력](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)

## Self-RAG와 Adaptive-RAG 입문

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_10_self_rag
.\.venv\Scripts\python.exe -X utf8 -B -m examples.step_11_adaptive_rag
```

- [10 Self-RAG](examples/step_10_self_rag.py)는 정해 둔 조건으로 모의 초안을 검사합니다. 세척 안내는 원문에 있어 근거를 통과하지만 배출 장소가 빠져 관련성·유용성에서 실패합니다. 출력은 `다음 행동 · 재검색`입니다. 논문에서는 모델이 학습한 reflection tokens로 검색 필요성, 자료 관련성, 근거, 유용성을 나타냅니다. [Asai 외 · Self-RAG](https://arxiv.org/abs/2310.11511)
- [11 Adaptive-RAG](examples/step_11_adaptive_rag.py)는 질문이 들어오면 검색 전에 규칙으로 경로를 고릅니다. 인사는 0회, 한 품목 규정은 1회, 두 품목 비교는 2회 검색합니다. 답변 검사 뒤 재검색은 09에서 다룹니다. 논문에서는 학습한 분류기가 질문 복잡도에 따라 검색 경로를 고릅니다. [Jeong 외 · Adaptive-RAG](https://aclanthology.org/2024.naacl-long.389/)

## 검색 조사 14문항 다시 실행

```powershell
.\.venv\Scripts\python.exe -X utf8 benchmark_pdf.py
```

[조사 실측 결과](benchmark_results.json)는 고정 질문 14개와 정답 청크, 네 방식의 순위와 상위 후보를 담습니다. 코드가 저장한 `benchmark_reproduced.json`과 대조할 수 있습니다. 근거가 있는 12문항에서 1위에 근거가 온 수는 BM25 8, E5 7, RRF 8, BGE 재정렬 10입니다. 근거가 없는 2문항은 이 집계에서 뺐습니다. 이 수치는 해당 PDF의 검색 순위만 평가합니다.

조사는 재현을 위해 14개 질문을 문서와 한 번에 묶어 임베딩하고, 정규화 벡터의 내적으로 순위를 계산합니다. 한 질문씩 SQLite로 실행하는 실습과 일부 하위 후보 순서가 달라질 수 있습니다. BGE는 혼합 상위 8개만 받기 때문에 그 밖의 근거는 검색어를 먼저 바꿔야 다시 들어올 수 있습니다.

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

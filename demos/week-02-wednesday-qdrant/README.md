# 수요일 · Qdrant와 혼합 검색

**“튀김하고 남은 식용유는 어디에 버려요?”**를 화요일과 같은 PDF와 E5 모델로 검색합니다. Qdrant는 Python 프로세스 안에서 실행합니다. API 키와 Docker 설치는 필요 없습니다.

## 준비

Python 3.13과 Node.js 24를 사용합니다. [화요일 실습 준비](../week-02-tuesday-pdf-rag/README.md#준비)를 먼저 마칩니다. 이미 `basics-vectors.sqlite3`에 43개가 들어 있다면 02번은 건너뛰어도 됩니다.

```powershell
# 시작 위치는 저장소의 demos/week-02-wednesday-qdrant 폴더입니다.
..\week-02-tuesday-pdf-rag\.venv\Scripts\python.exe -m pip install -r requirements.txt
Push-Location ../week-02-tuesday-pdf-rag
.\.venv\Scripts\python.exe -X utf8 -B examples/02_store.py
Pop-Location
```

화요일 PDF와 벡터 DB는 화요일 폴더에 둡니다. 수요일 예제는 DB를 읽기 전용으로 엽니다. 처음으로 화요일 02번을 실행하면 E5 모델을 내려받습니다.

## 실행

```powershell
..\week-02-tuesday-pdf-rag\.venv\Scripts\python.exe -X utf8 -B 01_chunking.py
..\week-02-tuesday-pdf-rag\.venv\Scripts\python.exe -X utf8 -B 02_qdrant.py
..\week-02-tuesday-pdf-rag\.venv\Scripts\python.exe -X utf8 -B 03_hybrid.py
```

- **01 청킹 비교** · PDF 8쪽을 160자씩 자르면 6개, 표 행으로 나누면 10개입니다. 1위끼리 놓고 어느 품목의 배출요령인지 읽어 보세요.
- **02 저장과 검색** · Qdrant 컬렉션에 384차원 벡터와 payload를 가진 포인트 43개를 넣습니다. 실제 PDF 청크의 `access_level`은 모두 `public`입니다. 별도 가상 데이터로 `page=8`에 `access_level=public`을 함께 걸어 보세요. 이 예제의 필터는 서버 인증과 별개의 기능입니다.
- **03 혼합 검색** · 글자 두 개씩 묶어 BM25 점수를 매기고, 점수가 양수인 청크를 순위에 넣습니다. 전체 벡터 순위와 합친 뒤 상위 8개를 출력합니다. 두 순위에 모두 있는 청크는 양쪽의 `1 / (60 + 순위)`를 더합니다. 표의 `—`는 BM25 순위에 들지 않았다는 뜻입니다.

Qdrant 데이터는 스크립트를 끝내면 사라집니다. 다시 실행할 때마다 화요일 DB를 읽어 컬렉션을 채웁니다.

- [Qdrant Python 로컬 모드](https://github.com/qdrant/qdrant-client#local-mode)
- [BM25 코드](https://github.com/dorianbrown/rank_bm25)
- [RRF 원 논문](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)

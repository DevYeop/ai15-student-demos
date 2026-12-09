# 수요일 · Qdrant와 혼합 검색

**“튀김하고 남은 식용유는 어디에 버려요?”**를 화요일과 같은 PDF와 E5 모델로 검색합니다. Qdrant는 Python 프로세스 안에서 실행합니다. API 키와 Docker 설치는 필요 없습니다.

## 준비

Python 3.13과 Node.js 24를 사용합니다. 터미널에서 `demos/week-02-wednesday-qdrant` 폴더를 연 뒤 처음 한 번만 수요일 가상환경을 만들고 패키지를 설치하세요.

**PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Git Bash (Windows)**

```bash
py -3.13 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

`python --version`이 3.13이라면 `python -m venv .venv`로 만들어도 됩니다. `py -3.13`이 Python을 찾지 못하면 `py -0p`에서 3.13의 이름을 확인하세요. 이름이 `Astral/CPython3.13.18`로 표시되면 `py -V:Astral/CPython3.13.18 -m venv .venv`로 실행합니다.

화요일 폴더의 `recycling.pdf`, `basics-vectors.sqlite3`, `.models/`와 Node.js 패키지를 함께 씁니다. 수요일 예제는 화요일 DB를 읽기 전용으로 엽니다.

화요일 자료가 아직 없다면 [화요일 실습 준비](../week-02-tuesday-pdf-rag/README.md#준비)에서 Node.js 패키지 설치와 PDF 다운로드를 따라 하세요. DB가 없다면 수요일 `.venv`를 활성화한 뒤 수요일 폴더에서 `python ../week-02-tuesday-pdf-rag/examples/02_store.py`를 실행합니다. E5와 BGE 파일은 없을 때 각각 처음 사용하는 예제에서 화요일 `.models/`로 내려받습니다.

## 실행

PowerShell에서는 `.\.venv\Scripts\Activate.ps1`, Git Bash에서는 `source .venv/Scripts/activate`로 수요일 `.venv`를 활성화하세요. Git Bash에서는 한글 출력을 위해 `export PYTHONUTF8=1`도 실행합니다. 수요일 `.venv`가 활성화되면 아래처럼 실행하세요.

```text
python examples/01_chunking.py
python examples/02_qdrant.py
python examples/03_payload.py
python examples/04_bm25.py
python examples/05_rrf.py
python examples/06_rerank.py
```

PowerShell에서 실행 정책 때문에 활성화가 막히면 `python` 대신 `.\.venv\Scripts\python.exe`를 써서 실행하세요.

VS Code에서는 수요일 폴더를 열고 Microsoft의 **Python** 확장을 설치하세요. 명령 팔레트(`Ctrl+Shift+P`)에서 **Python: Select Interpreter**를 열어 `.venv\Scripts\python.exe`를 고릅니다. 탐색기의 `examples`에서 예제 파일을 열고 오른쪽 위 **Run Python File**을 누르면 터미널에 결과가 나옵니다.

## 콘솔에서 볼 결과

1. **청킹** · PDF 8쪽을 160자씩 자르면 6개, 표의 행으로 나누면 10개입니다. 보고서처럼 문단이 보이는 문서는 문단으로 나눌 수도 있습니다. 두 검색의 1위 원문을 비교하세요. 별도의 네 문장 예시에서는 이웃한 문장의 E5 유사도가 가장 낮은 곳에서 한 번 자릅니다. 실제 문서는 주제가 여러 번 바뀌고 중간 경계가 흐릴 수 있습니다. 문장을 벡터로 바꾸는 비용도 드니 예시 문서로 기준을 먼저 확인하세요.
2. **벡터 검색** · 화요일에 만든 384차원 벡터 43개와 포인트 ID를 Qdrant에 넣습니다. 질문도 같은 E5 모델로 벡터를 만들어 검색합니다. 1위는 ID `39`, 코사인 유사도 `0.860`이고 payload는 `{}`입니다.
3. **본문·쪽 번호와 필터** · 같은 벡터에 본문, 쪽 번호, 접근 수준을 payload로 넣습니다. 1위에서 `8:8`의 본문을 읽어 보세요. 가상 메모를 더한 예제에서는 8쪽 조건에 11개, `public` 조건까지 걸면 10개가 남습니다. 실제 PDF의 청크 43개는 모두 공개입니다.
4. **BM25** · `식용유`를 `식용`, `용유`처럼 나눕니다. BM25는 질문 조각이 문서에 얼마나 자주 나오는지, 전체 문서에서 얼마나 드문지, 문서가 얼마나 긴지 반영합니다. 양수인 9개가 출력되고 `8:8`이 1위입니다.
5. **RRF** · BM25 순위 9개와 벡터 순위 43개를 합쳐 후보 8개를 고릅니다. 청크가 양쪽에 있으면 각각의 `1 / (60 + 순위)`를 더합니다. `—`는 BM25 순위 밖이라는 표시입니다.
6. **BGE 리랭크** · 질문과 후보 본문을 짝지어 BGE에 넣고 8개를 다시 채점합니다. `8:8`은 1위에 남고 `1:2`는 4위에서 2위로 올라갑니다. 1위 원문에서 수거장소와 전용수거함을 찾아보세요.

Qdrant 데이터는 스크립트를 끝내면 사라집니다. 다시 실행할 때마다 화요일 DB를 읽어 컬렉션을 채웁니다.

- [Qdrant Python 로컬 모드](https://github.com/qdrant/qdrant-client#local-mode)
- [BM25 코드](https://github.com/dorianbrown/rank_bm25)
- [RRF 원 논문](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)
- [BAAI BGE 리랭커](https://huggingface.co/BAAI/bge-reranker-v2-m3)

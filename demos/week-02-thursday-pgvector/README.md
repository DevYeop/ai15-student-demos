# PostgreSQL + pgvector로 권한별 근거 찾기

화요일 질문 **“튀김하고 남은 식용유는 어디에 버려요?”**를 그대로 씁니다. 공개 PDF 43개 청크는 화요일 SQLite에서 읽습니다. PostgreSQL에는 같은 E5 384차원 벡터와 가상의 강사 전용 공지 한 건을 넣습니다.

권한 시연에서는 **일반 인사 안내와 연봉 테이블**을 비교합니다. 수요일처럼 독립형 Qdrant의 포인트마다 등급을 넣으면 연봉 테이블의 세 포인트를 일괄 갱신합니다. PostgreSQL+pgvector에서는 문서 등급 한 행을 고치고, 검색할 때 `JOIN`으로 새 등급을 읽습니다.

교육생은 **PGlite**로 실습합니다. Node.js에서 PostgreSQL 엔진과 `pgvector`를 띄우므로 PostgreSQL이나 Docker를 따로 설치할 필요가 없습니다. [PGlite 소개](https://pglite.dev/docs/about)

## 한 번에 실행

Python 3.13과 Node.js 24를 설치하고 화요일·목요일 폴더를 같은 `demos` 아래에 두세요. 목요일 폴더에서 아래 명령을 실행합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-demo.ps1
```

첫 실행에는 필요한 패키지와 모델을 내려받습니다. 화요일 SQLite가 없으면 공식 PDF를 받아 만듭니다. PGlite가 시작되면 실습 데이터를 채우고 검색 비교 결과를 출력한 뒤 질문 서버를 띄웁니다. `127.0.0.1:8010`이 표시되면 다른 PowerShell 창에서 아래 명령을 실행하세요.

```powershell
.\.venv\Scripts\python.exe -X utf8 06_check.py --brief
```

첫 창에서 `Ctrl+C`를 누르면 질문 서버와 PGlite가 종료됩니다. 기본 포트를 이미 사용 중이면 시작 명령에 `-DbPort 55438 -ApiPort 8011`처럼 빈 포트 두 개를 지정하세요. 이때 검사 창에서도 `$env:AI15_THU_API_PORT = '8011'`을 설정합니다.

## 코드 읽는 순서

```mermaid
flowchart TD
    Setup["start-demo.ps1 · PGlite 실행"] --> Seed["01_seed.py · 문서 권한과 벡터 저장"]
    Seed --> Compare["02_compare.py · 같은 벡터로 검색 결과 확인"]
    Compare --> Update["03_salary_access.sql · 일반 안내와 인사팀 연봉표"]
    Update --> Session["05_server.py · 로그인 세션에서 역할 확인"]
    Session --> Search["03_search.sql · 허용된 청크만 검색"]
    Search --> Graph["04_graph.py · 근거 확인, 리랭크, 답변 검사"]
    Graph -->|통과| Answer["출처를 붙여 답변"]
    Graph -->|근거 부족 또는 검사 실패| Hold["답변 보류"]
    Check["06_check.py · 같은 질문을 두 계정으로 보내기"] -.-> Session
```

| 파일 | 수업에서 보여줄 부분 |
| --- | --- |
| `01_seed.py` | 권한은 `documents`에 두고, 청크의 `document_id`가 그 문서를 가리킵니다. |
| `02_compare.py` | `embedding <=> …`는 코사인 거리입니다. 값이 작은 청크부터 출력합니다. |
| `03_salary_access.sql` | 직원은 안내 1건, 인사팀은 안내와 연봉 행 4건을 봅니다. 권한 한 행을 바꾸면 직원도 4건을 봅니다. |
| `03_search.sql` | `JOIN`으로 문서 등급을 읽은 뒤 `WHERE`에서 보이는 문서를 고릅니다. 키워드·벡터 검색이 그 목록을 씁니다. |
| `05_server.py` | `session_role`에서 로그인 세션을 읽어 서버가 확인한 역할을 검색에 넘깁니다. |
| `04_graph.py` | 근거가 충분하면 BGE 리랭크와 고정 초안 검사로 넘어갑니다. 근거가 없거나 검사에 실패하면 `hold`로 갑니다. |
| `06_check.py` | 같은 실습실 질문을 교육생과 강사 계정으로 보냅니다. 교육생은 보류, 강사는 가상 공지를 인용합니다. |

## 수동 설치 · Python과 화요일 데이터

두 요일 폴더를 같은 `demos` 아래에 둡니다. Windows PowerShell, Python 3.13, Node.js 24가 필요합니다. 먼저 `demos`에서 목요일 가상환경을 만드세요.

```powershell
Set-Location week-02-thursday-pgvector
py -3.13 -m venv .venv
$thuPython = (Resolve-Path '.\.venv\Scripts\python.exe').Path
& $thuPython -m pip install -r requirements.txt
```

화요일에 공개 PDF와 SQLite를 이미 만들었다면 DB 실행으로 넘어가세요. 화요일 데이터가 없다면 같은 창에서 아래 명령을 실행하세요.

```powershell
Set-Location ..\week-02-tuesday-pdf-rag
npm.cmd ci
curl.exe -fL 'https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851' -o recycling.pdf
Get-FileHash recycling.pdf -Algorithm SHA256
& $thuPython examples\02_store.py
Set-Location ..\week-02-thursday-pgvector
```

PDF SHA-256은 `BF8ABF8D73F566D7E01AA3C4100EE8D5434E6F02F082B3B44AC96125BB4D57B2`입니다. 첫 실행에는 화요일 폴더 `.models/`에 E5와 BGE 파일을 내려받습니다. LLM API 키 없이 실행합니다. [국가법령정보센터 · 공개 PDF](https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851)

`py -3.13`이 설치된 Python을 찾지 못하면 `py -0p`로 목록을 확인하세요. 목록에 표시되는 Python 3.13 실행 파일의 경로를 사용해 가상환경을 만들 수 있습니다.

## 실습 DB 실행

PGlite 절차를 먼저 따라 하세요. 로컬 PostgreSQL이나 Docker 환경이 준비된 경우에는 해당 접속 주소를 사용할 수 있습니다. `01_seed.py`를 다시 실행하면 `ai15_thu`의 실습 테이블 두 개를 새로 채웁니다.

### PGlite로 준비 · 교육생 기본 경로

새 PowerShell 창에서 실행하세요. 메모리에 실습 전용 PostgreSQL WASM 엔진을 띄웁니다. 창을 닫으면 DB도 사라집니다. [PGlite · 소켓](https://pglite.dev/docs/pglite-socket) · [PGlite · pgvector](https://pglite.dev/extensions/#pgvector)

```powershell
npx.cmd --yes --package=@electric-sql/pglite@0.6.3 --package=@electric-sql/pglite-socket@0.3.3 --package=@electric-sql/pglite-pgvector@0.1.3 pglite-server --host=127.0.0.1 --port=55437 --db=memory:// '--extensions=@electric-sql/pglite-pgvector:vector'
```

첫 창의 접속 주소를 바꿉니다.

```powershell
$env:AI15_THU_DATABASE_URL = 'postgresql://postgres:postgres@127.0.0.1:55437/postgres?sslmode=disable'
```

### Docker로 준비할 때 · 선택

새 PowerShell 창에서 실행하세요. 첫 실행은 이미지를 내려받습니다. `Ctrl+C`로 끝내면 이 실습 컨테이너가 종료됩니다. [pgvector · Docker 이미지](https://github.com/pgvector/pgvector#docker)

```powershell
docker run --rm --name ai15-thursday-pgvector -p 127.0.0.1:55437:5432 --tmpfs /var/lib/postgresql/data -e POSTGRES_PASSWORD=ai15demo -e POSTGRES_DB=ai15 -e PGDATA=/var/lib/postgresql/data/pgdata pgvector/pgvector:1.0.0-pg17-bookworm
```

목요일 폴더가 열린 첫 창에 입력하세요.

```powershell
$env:AI15_THU_DATABASE_URL = 'postgresql://postgres:ai15demo@127.0.0.1:55437/ai15'
```

## 01–02 같은 질문으로 DB 비교

```powershell
& $thuPython 01_seed.py
& $thuPython 02_compare.py
```

| 순위 | SQLite + sqlite-vec | PostgreSQL + pgvector |
| --- | --- | --- |
| 1 | `8:8` / 0.139760 | `8:8` / 0.139760 |
| 2 | `3:2` / 0.157875 | `3:2` / 0.157875 |
| 3 | `2:1` / 0.164125 | `2:1` / 0.164125 |

코사인 거리는 작을수록 가깝습니다. `02_compare.py`는 43개 공개 청크에서 상위 3개의 ID와 거리 오차를 확인합니다. [pgvector · 벡터 연산자](https://github.com/pgvector/pgvector#vector-operators)

## 일반 인사 안내와 연봉 테이블

일반 직원은 인사 안내 한 건을 읽고, 인사팀은 연봉 행 세 개도 함께 읽습니다. 연봉 행은 공개 봉급표의 2026년 일반직 9급 1~3호봉을 가져와 월봉급의 12배로 계산했습니다. 실습에서는 이 표를 인사팀 전용으로 가정합니다. [실행용 SQL](03_salary_access.sql) · [인사혁신처 · 2026년 봉급표](https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/)

연봉 문서의 등급을 한 행 변경하면 직원 조회가 **1건 → 4건**으로 바뀝니다. 포인트에 권한 값을 복제한 독립형 Qdrant 설계는 해당 포인트 3개를 일괄 갱신합니다. 문서 권한을 정규화하면 관리할 복사본이 줄어듭니다.

Harper 4.0.0의 이용권 데이터 실험에서 보고된 쓰기 처리량은 정규화 13,000레코드/초, 반정규화 1,100레코드/초였습니다. [Harper · 정규화 벤치마크](https://www.harper.fast/resources/normalized-vs-denormalized-lookup-speed-comparison)

## 분리배출 데이터로 권한 행 갱신 복습

`01_seed.py`로 채운 실습 DB에서 아래 SQL을 순서대로 실행합니다. 공개 PDF의 문서 등급을 강사 전용으로 바꾸면 공개 검색 대상은 43개에서 0개가 됩니다. `ROLLBACK` 뒤에는 다시 43개입니다.

변경 전, 변경 후, 롤백 후의 공개 청크 수를 차례로 확인하세요. [실행용 SQL](03_update_audience.sql)

## 03–06 로그인별 후보와 답변 비교

수동으로 DB를 준비했다면 첫 창에서 서버를 시작하세요. 종료할 때는 `Ctrl+C`를 누릅니다.

```powershell
& $thuPython 05_server.py
```

다른 PowerShell 창에서 목요일 폴더를 열고 두 세션의 결과를 비교하세요.

```powershell
$thuPython = (Resolve-Path '.\.venv\Scripts\python.exe').Path
$env:PYTHONIOENCODING = 'utf-8'
& $thuPython 06_check.py
```

1. 일반 계정 `learner / learner-demo`로 로그인하면 공개 PDF 8쪽을 근거로 답합니다.
2. 강사 계정 `instructor / instructor-demo`의 두 검색 후보군과 BGE 상위 3개에는 `lab:oil`이 들어갑니다. 이 계정의 답은 가상 실습실 공지를 근거로 씁니다.
3. 두 계정에서 “AI 실습실에서 튀김하고 남은 식용유는 어디에 버려요?”를 물어보세요. 일반 계정은 두 후보군과 RRF 결과에 `lab:oil`이 없어서 BGE와 초안 전에 보류합니다. 강사 계정은 가상 공지를 근거로 답합니다.
4. “우리 아파트 식용유 수거함은 몇 동 앞에 있어요?”는 검색 후보가 있어도 근거 부족으로 보류합니다. 이 질문은 BGE와 초안 단계를 건너뜁니다.

`03_search.sql`은 서버 세션에서 조회한 권한으로 청크를 좁힌 다음 키워드 후보 5개와 벡터 후보 5개를 각각 뽑습니다. 키워드는 겹치는 두 글자 조각 수로 비교합니다. RRF는 청크마다 두 순위의 `1 / (60 + 순위)`를 더합니다. 한쪽 목록에 없으면 그쪽 점수는 0입니다.

`04_graph.py`는 RRF 상위 8개에서 승인된 근거 문장이 있는지 검사합니다. 근거가 있으면 BGE 점수로 3개를 고릅니다. 거기서 찾은 근거로 고정 초안을 내고 청크 관련성·근거 충실도·답변 충족도를 문자열로 확인합니다. 판정 기준은 이 수업 질문에 맞춘 예시입니다. [워털루대 · RRF 논문](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) · [BAAI · BGE 리랭커](https://huggingface.co/BAAI/bge-reranker-v2-m3) · [LangGraph · Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)

## 막혔을 때

- `No module named 'psycopg'` 또는 `langgraph`가 보이면 목요일 `.venv`에서 `requirements.txt`를 설치하세요.
- `no such table: chunks`가 보이면 화요일 `examples\02_store.py`를 먼저 실행하세요. 기본 SQLite 경로를 바꿨다면 `AI15_THU_SQLITE`에 절대 경로를 적으세요.
- `connection refused`나 시간 초과가 뜨면 DB 창이 열려 있고 주소와 포트가 일치하는지 확인하세요. PGlite를 다시 켜면 `01_seed.py`부터 실행해야 합니다.
- 비교 프로그램은 SQLite를 읽기 전용으로 엽니다. 가상 계정과 로컬 HTTP는 수업 환경 전용입니다.

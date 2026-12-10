# 목요일 · 연봉표 권한 검색

같은 질문 **“9급 1호봉의 연 기본급은 얼마예요?”**를 두 계정에서 검색합니다. 일반 직원은 인사 안내만 검색해 답변을 보류하고, 인사팀은 연봉표를 근거로 **25,596,000원**이라고 답합니다.

[salary_schedule.csv](salary_schedule.csv)는 인사혁신처의 2026년 일반직 9급 1~3호봉 월봉급을 담습니다. 연 기본급은 월봉급 × 12입니다. 공개 봉급표를 실습에서 인사팀 전용으로 가정합니다. [인사혁신처 · 2026년 봉급표](https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/)

## 실행

Python 3.13과 Node.js 24를 설치하고 화요일·목요일 폴더를 같은 `demos` 아래에 두세요. 목요일 폴더의 가상환경에서 처음 한 번 패키지를 설치합니다.

```shell
python -m pip install -r requirements.txt
```

이후 맥 터미널과 Windows PowerShell에서 같은 명령으로 실행합니다. 첫 실행에는 Node 패키지와 모델을 내려받고, 화면을 열면 PGlite와 질문 서버를 함께 준비합니다.

```shell
streamlit run 07_streamlit.py
```

| 역할 | 계정 | 비밀번호 |
| --- | --- | --- |
| 일반 직원 | `employee` | `employee-demo` |
| 인사팀 | `hr` | `hr-demo` |

## 콘솔에서 그래프 실행

같은 폴더에서 `python 04_graph.py`를 실행하면 두 역할의 RRF 후보, BGE 순위, 답변을 터미널에서 확인할 수 있습니다.

## 코드에서 볼 부분

서버 세션에서 역할 확인 → 문서 메타데이터로 검색 범위 분기 → 키워드·벡터 후보를 RRF로 통합 → 근거가 있으면 BGE로 재정렬 → 답변과 출처 또는 보류.

| 코드 | 확인할 내용 |
| --- | --- |
| [payroll_runtime.py](payroll_runtime.py) · [01_seed.py](01_seed.py) | Streamlit이 PGlite를 시작하고 CSV를 읽어 문서와 벡터를 저장한 뒤 질문 서버를 켭니다. |
| [05_server.py](05_server.py) | `session_role()`이 쿠키의 세션 토큰으로 계정을 찾아 서버 역할표를 읽습니다. |
| [03_search.sql](03_search.sql) | `allowed`가 `JOIN`과 역할 조건으로 허용 목록을 만듭니다. 키워드와 벡터 검색은 이 목록에서 후보를 뽑고 RRF로 순위를 합칩니다. |
| [04_graph.py](04_graph.py) | `qualify`가 질문에 답할 청크를 확인합니다. 조건 분기가 BGE 리랭크 또는 `hold`로 연결합니다. |
| [07_streamlit.py](07_streamlit.py) | `post("ask", …)`로 질문을 보내고, 서버가 돌려준 답변과 원문 링크를 표시합니다. |
| [03_salary_access.sql](03_salary_access.sql) | `UPDATE`로 연봉표의 문서 권한 한 행을 바꾸고, 직원이 볼 수 있는 후보 수를 비교합니다. |

```mermaid
flowchart LR
    Q["같은 연 기본급 질문"] --> S["서버가 로그인 역할 확인"]
    S -->|일반 직원| E["일반 안내만 검색"] --> H["답변 보류"]
    S -->|인사팀| R["연봉표도 검색"] --> A["25,596,000원 · 원문 링크"]
```

[03_salary_access.sql](03_salary_access.sql)은 권한 규칙만 따로 확인하는 예제입니다. 분리형은 SQLite에 문서·권한, Qdrant에 벡터를 둡니다. 벡터 검색을 별도로 확장하기 쉽고, payload에 권한을 복제하면 문서 등급 변경 때 해당 포인트도 갱신해야 합니다. PostgreSQL+pgvector는 문서 권한 한 행을 바꾸고 JOIN으로 읽지만, 벡터 검색과 다른 DB 작업이 자원을 함께 사용합니다.

# 목요일 · 연봉표 권한 검색

같은 질문 **“9급 1호봉의 연 기본급은 얼마예요?”**를 두 계정에서 검색합니다. 일반 직원은 인사 안내만 검색해 답변을 보류하고, 인사팀은 연봉표를 근거로 **25,596,000원**이라고 답합니다.

[salary_schedule.csv](salary_schedule.csv)는 인사혁신처의 2026년 일반직 9급 1~3호봉 월봉급을 담습니다. 연 기본급은 월봉급 × 12입니다. 공개 봉급표를 실습에서 인사팀 전용으로 가정합니다. [인사혁신처 · 2026년 봉급표](https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/)

## 실행

Python 3.13과 Node.js 24를 설치하고 화요일·목요일 폴더를 같은 `demos` 아래에 두세요. 목요일 폴더의 첫 PowerShell 창에서 실행합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-demo.ps1 -WithStreamlit
```

`127.0.0.1:8010`이 표시되면 두 번째 PowerShell 창에서 최종 예제를 실행하세요. 첫 실행에는 패키지와 모델을 내려받습니다.

```powershell
.\.venv\streamlit\Scripts\python.exe -X utf8 -m streamlit run 07_streamlit.py --server.address 127.0.0.1
```

브라우저에서 `employee / employee-demo`와 `hr / hr-demo`로 번갈아 로그인해 같은 질문을 검색하세요. 콘솔에서는 `.\.venv\Scripts\python.exe -X utf8 06_check.py --brief`로 비교할 수 있습니다. 각 창에서 `Ctrl+C`로 종료합니다.

기본 포트가 사용 중이면 첫 명령에 `-DbPort 55438 -ApiPort 8011`을 추가하고, 두 번째 창에서 `$env:AI15_THU_API_PORT = '8011'`을 설정하세요.

## 코드에서 볼 부분

| 코드 | 확인할 내용 |
| --- | --- |
| [01_seed.py](01_seed.py) | CSV를 읽고 일반 안내는 공개, 연봉표는 인사팀 전용으로 저장합니다. |
| [05_server.py](05_server.py) | 서버가 로그인 세션으로 직원과 인사팀을 구분합니다. |
| [03_search.sql](03_search.sql) | 문서 권한을 `JOIN`으로 읽고, 허용된 청크만 검색합니다. |
| [04_graph.py](04_graph.py) | 질문에 답할 근거가 있으면 출처가 딸린 답변을 만들고, 부족하면 보류합니다. |
| [07_streamlit.py](07_streamlit.py) | 검색 후보, 답변, 공식 봉급표 링크를 확인합니다. |

```mermaid
flowchart LR
    Q["같은 연 기본급 질문"] --> S["서버가 로그인 역할 확인"]
    S -->|일반 직원| E["일반 안내만 검색"] --> H["답변 보류"]
    S -->|인사팀| R["연봉표도 검색"] --> A["25,596,000원 · 원문 링크"]
```

[03_salary_access.sql](03_salary_access.sql)은 권한 규칙만 따로 확인하는 예제입니다. 연봉표를 Qdrant처럼 포인트마다 권한을 복제해 저장하면 포인트 세 개를 일괄 갱신합니다. PostgreSQL+pgvector에서는 문서 권한 한 행을 바꿉니다.

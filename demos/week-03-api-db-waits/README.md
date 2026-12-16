# AI API 응답과 DB 쓰기 대기

## 1. 시안 생성과 Eval

Python 3.11 이상으로 이 폴더에서 실행합니다.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m uvicorn server:app
```

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn server:app
```

[실습 화면](http://127.0.0.1:8000/)에서 **정상**, **느린 응답**, **첫 호출만 503**을 차례로 실행합니다. 각 응답을 선택하고 **5초 제한과 1회 재시도 적용**을 켜기 전후를 비교하세요. 화면에서 기다린 시간, 워커에서 걸린 시간, 호출 횟수와 각 호출의 결과가 나옵니다.

터미널에서 `python api_eval.py`를 실행하면 세 사례의 상태·호출 횟수·시간 기준을 판정합니다. 자동 평가는 워커의 시간을 봅니다. 브라우저는 2초 간격으로 상태를 조회하므로 화면 시간에는 완료를 발견하기까지의 시간이 더해집니다. 가상 API와 작업 상태는 서버 한 프로세스 안에서만 동작합니다.

## 2. SQLite와 PostgreSQL의 쓰기 대기

가상환경을 활성화했거나 그 안의 Python을 사용 중인 터미널에서 실행합니다. SQLite는 Python에 포함됩니다.

```sh
python db_locks.py
```

PostgreSQL은 Docker가 실행 중이라면 아래 명령으로 실습용 DB를 띄울 수 있습니다. 로컬에 PostgreSQL이 있다면 가상 데이터에 쓸 별도 DB의 접속 주소를 `--postgres`에 넘기세요.

```sh
docker run --rm --name ai15-lock-db -e POSTGRES_HOST_AUTH_METHOD=trust -p 127.0.0.1:55432:5432 -d postgres:16
docker exec ai15-lock-db pg_isready
python db_locks.py --postgres postgresql://postgres@127.0.0.1:55432/postgres
docker stop ai15-lock-db
```

`pg_isready`가 접속 가능 상태를 표시한 뒤 Python 명령을 실행합니다. 두 연결 중 A가 101번에 쓰고, B가 102번 또는 101번에 씁니다. A는 B가 먼저 끝나면 바로 커밋하고, B가 기다리면 약 2초 뒤 커밋합니다. 두 DB에서 **B가 A 커밋 전에 끝났는지** 비교하세요.

## 3. 같은 요청의 중복 과금 막기

```sh
python idempotency.py
```

같은 키를 넣은 요청 두 건을 별도 SQLite 연결로 보냅니다. 수정 전에는 작업과 가상 과금 기록이 2건씩 생깁니다. 수정 후에는 `UNIQUE(request_key)`와 `ON CONFLICT … DO NOTHING`으로 작업과 과금 기록이 1건씩만 생기고, 두 응답은 같은 작업 ID를 반환합니다. 새 키로 보낸 요청은 새 작업을 만듭니다.

과금은 SQLite 테이블에 기록하는 모의 동작입니다. 실제 결제를 연결할 때는 결제 서비스에 같은 멱등성 키를 전달하는 방식도 함께 확인합니다. [Stripe · 멱등 요청](https://docs.stripe.com/api/idempotent_requests)

[12/16 수업 교안](https://ai15-week2-monday-lesson.vercel.app/week3-api-db-waits/)

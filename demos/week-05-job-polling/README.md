# 202 응답과 상태 폴링

`server.py`는 생성 요청을 받고 작업 ID를 `202` 응답으로 먼저 돌려줍니다. `index.html`은 2초씩 기다렸다가 그 ID로 다시 조회합니다. 완료나 실패가 오면 메시지를 표시하고 멈춥니다.

## 실행

Python 3.11 이상으로 이 폴더에서 실행합니다.

```powershell
# Windows PowerShell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m uvicorn server:app
```

```sh
# macOS
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn server:app
```

[실습 화면](http://127.0.0.1:8000/)에서 **생성 요청**을 누르세요. 개발자 도구의 **Network**에서 `POST /jobs`의 202와 여러 번의 `GET /jobs/{jobId}`를 확인할 수 있습니다. **실패 예시**를 체크해 다시 누르면 실패 메시지가 뜨고 조회가 멈춥니다.

실습에서는 5초 대기로 생성을 흉내 내고 서버 한 프로세스의 메모리에 상태를 저장합니다. 서버를 재시작하면 작업 기록이 사라집니다.

[통합 교안 · 202 응답과 폴링](https://ai15-week2-monday-lesson.vercel.app/week3-enrollment/#11)

# 수강신청 중복 · 로그와 트레이싱

한 교육생이 같은 강좌를 동시에 두 번 신청합니다. 로그에서 두 요청이 각각 몇 건을 읽고 저장했는지 확인합니다. 정상이라면 최종 신청은 한 건입니다.

## 실행

Python 3.11 이상이 필요합니다. 외부 패키지는 없으므로 Python이 있으면 이 폴더에서 `python enrollment.py --compare 20`으로 바로 비교할 수 있습니다. macOS에서는 `python3`를 쓰세요.

가상환경에서 실행하려면 아래 명령을 사용합니다.

```powershell
# Windows PowerShell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe enrollment.py --compare 20
```

```sh
# macOS
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python enrollment.py --compare 20
```

## 브라우저에서 비교

1. `python enrollment.py --mode before`로 서버를 열고 [실습 화면](http://127.0.0.1:8000/)에서 **같은 신청 두 건 보내기**를 한 번 누릅니다. `201`이 두 번 나오고 신청이 2건 남습니다.
2. `Ctrl+C`로 서버를 종료합니다. `python enrollment.py --mode after`로 다시 열어 새로고침한 뒤 같은 버튼을 누릅니다. `201`과 `409`가 한 번씩 나오고 신청이 1건 남습니다.
3. `read_count → insert → response`를 요청 ID별로 읽어 두 결과가 갈린 단계를 찾습니다. 먼저 끝나는 요청은 실행마다 달라질 수 있습니다.

서버를 재시작하면 SQLite가 비워집니다. 브라우저에서는 두 요청이 겹치도록 0.3초를 기다립니다. 겹치지 않았으면 서버를 재시작하고 다시 눌러 보세요. 콘솔 비교는 두 요청이 조회를 마칠 때까지 기다리므로 20회 모두 같은 조건으로 시작합니다.

## 숫자 읽기

정상 1회는 **생성 응답 `201` 한 건, 중복 응답 `409` 한 건, DB에 저장된 신청 한 건**을 모두 만족한 경우입니다. `at_ms`는 실험 시작부터의 시점이고 `elapsed_ms`는 요청의 서버 내부 처리 시간입니다. 출력 시간에는 재현용 대기가 포함됩니다.

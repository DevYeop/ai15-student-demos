# 사내 챗봇 설계 실습

Python 3.11 이상이 필요합니다. 이 폴더에서 실행하세요. 모든 문서와 금액은 가상입니다.

Windows PowerShell

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/Activate.ps1
```

macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
source .venv/bin/activate
```

```sh
python question_split.py --role employee
python question_split.py --role hr
python question_split.py --role guest
python question_split.py --role employee "출장비 알려줘"
python optimistic_lock.py
```

복합 질문은 `랑`, `하고`, `그리고`로 나눈 가상 예제입니다. 일반 직원은 출장비만 받고, 인사팀은 둘 다 받고, 게스트는 답을 보류합니다. 수업에서는 CLI 옵션으로 역할을 바꿉니다. 서비스에서는 로그인 세션에서 역할을 확인합니다.

낙관적 락 예제는 A와 B가 처음에 같은 버전을 읽은 상황을 순서대로 재현합니다. 버전 검사 전에는 B가 A의 변경을 덮어쓰고, 검사 후에는 B의 저장이 거절됩니다.

[목요일 교안](https://ai15-week2-monday-lesson.vercel.app/week3-chatbot-design/)

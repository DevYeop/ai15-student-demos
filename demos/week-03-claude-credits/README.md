# Claude SDK로 두 질문 확인하기

수업 안내문에 답이 있는 질문과 없는 질문을 각각 확인합니다. `demo.py`에서 안내문과 두 질문을 바꿔 자기 프로젝트에 적용할 수 있습니다.

## 키 없이 먼저 실행

```sh
python demo.py
```

예시 답안 두 개가 필수 문구 검사를 통과하는지 보여줍니다. macOS에서 `python`이 없으면 `python3`를 쓰세요.

## 실제 Claude 호출

Windows PowerShell

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
```

`.env`에 `ANTHROPIC_API_KEY` 값을 넣고 Windows는 `./.venv/Scripts/python.exe demo.py --live`, macOS는 `.venv/bin/python demo.py --live`로 실행합니다. 질문당 한 번 호출하며 `input_tokens`와 `output_tokens`를 출력합니다. 필수 문구 검사는 이 예제 문항의 정답 조건입니다.

## Duet에 줄 별도 과제

> 아래 수업 안내문에서 답을 확인할 수 있는 질문 2개와 확인할 수 없는 질문 2개를 만들어줘. 각 질문에 기대 답변과 근거 문장을 붙여 표로 정리해줘. 안내문에 없는 사실은 ‘확인 불가’로 표시해줘.

교육생이 만든 질문을 원문과 대조한 뒤 `CASES`에 옮겨 같은 코드로 다시 실행합니다. Duet에서 만든 초안을 검토한 뒤 실습에 쓸 문제로 확정합니다.

## SDK 기능별 예제

아래 명령은 `.env`의 API 키를 사용합니다. 가상환경을 활성화했거나 `python` 자리에 가상환경 Python 경로를 넣었다면 필요한 기능만 실행하세요.

| 실행 | 확인할 것 |
| --- | --- |
| `python sdk_features.py stream` | 답변이 들어오는 부분부터 출력 |
| `python sdk_features.py json` | 안내문에서 준비물만 `items` 배열로 추출 |
| `python sdk_features.py tool` | Claude가 일정 조회를 요청하고 Python이 예시 일정을 반환 |
| `python sdk_features.py image notice.png` | 지정한 공지 이미지에서 준비물을 읽어 답변 |
| `python sdk_features.py tokens` | 답변 생성 전에 안내문의 입력 토큰 수 확인 |

이미지 실습은 같이 들어 있는 가상 공지 `notice.png`나 직접 만든 PNG·JPEG를 사용합니다. `tool`은 함수 요청과 최종 답변을 위해 API를 두 번 호출합니다. 다른 예제는 기능별로 한 번 요청합니다.

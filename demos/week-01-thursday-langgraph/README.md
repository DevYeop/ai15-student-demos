# 12월 3일 LangGraph 질문 라우팅 실습

질문을 보내고 어떤 노드를 거쳤는지 확인해 보세요. 터미널과 Streamlit 화면에 경로와 모델 호출 횟수가 나옵니다.

## 설치와 실행

이 폴더에서 Python 3.11로 실행하세요. PowerShell 명령입니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env`를 열어 `ANTHROPIC_API_KEY=` 뒤에 본인 키를 넣으세요. 이미 `.env`가 있으면 복사 명령을 건너뛰세요. 실행 환경에도 키가 있으면 그 값을 먼저 읽습니다.

```powershell
.\.venv\Scripts\python.exe graph.py "가상환경은 왜 쓰나요?"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS와 Linux에서는 Python 경로를 `./.venv/bin/python`으로 바꾸고 `cp .env.example .env`로 복사하세요. 질문을 실행하면 Claude Haiku API를 호출합니다.

## 질문 세 가지

| 질문 | 노드 경로 | 모델 호출 |
| --- | --- | --- |
| 가상환경은 왜 쓰나요? | `classify → decide_format → answer_text` | 3회 |
| 저녁 메뉴 추천해 줘. 한식·중식·일식으로 골라 볼래. | `classify → decide_format → answer_json` | 3회 |
| Python으로 CSV 읽는 코드를 보여줘. | `classify → answer_code` | 2회 |

`graph.py`의 `add_conditional_edges` 두 곳을 읽어 보세요. Claude가 먼저 일반 질문인지 코드 요청인지 분류합니다. 설명과 코드를 함께 요청하면 코드 경로로 갑니다. 일반 질문은 두 번째 모델 호출에서 글로 설명할지, 화면에서 고를 수 있도록 JSON 필드가 필요한지 판단합니다.

메뉴 질문을 보낸 뒤 **분류로 골라 보기**에서 원하는 분류를 고르세요. 필터를 바꿀 때는 이미 받은 결과를 사용합니다. **JSON 보기**를 열면 화면이 읽은 `{"items": [{"category": "한식", "name": "비빔밥"}]}` 형식을 확인할 수 있어요. 분류별 책 추천처럼 두 필드에 담을 수 있는 질문도 같은 형식을 씁니다. 다른 필드가 필요한 JSON 요청에는 글로 답하고 실습에서 지원하는 형식을 안내합니다.

일반 글은 `StrOutputParser()`로, JSON은 `JsonOutputParser()`로 읽어요. JSON 경로에서는 원문 문법을 확인한 뒤 `items`의 각 항목에 `category`와 `name`이 들어 있는지 검사합니다. 모델이 허용된 분류 값을 벗어나면 해당 노드에서 멈춥니다.

## API 키 없이 테스트하기

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

테스트는 모의 모델을 사용해 질문마다 답변 노드가 하나만 실행되는지 확인합니다. 잘못된 분류와 JSON, 화면에서 분류를 바꿨을 때 모델을 다시 호출하는지도 검사합니다. [LangGraph 공식 조건부 연결 문서](https://docs.langchain.com/oss/python/langgraph/graph-api#conditional-edges)

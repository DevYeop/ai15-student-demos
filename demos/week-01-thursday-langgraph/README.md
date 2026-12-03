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

## 코드 읽는 순서

### 작은 예제부터

`graph.py`가 어렵게 느껴지면 `examples/`의 예제를 번호대로 읽고 실행해 보세요. 단계마다 무엇이 바뀌는지는 표에 적었습니다.

| 순서 | 파일 | 이번에 바뀌는 것 | 필요한 키 |
| --- | --- | --- | --- |
| 01 Claude 한 노드 | [`01_claude_graph.py`](examples/01_claude_graph.py) | 노드 하나가 Claude에게 질문하고 답을 받습니다. | Anthropic |
| 02 OpenAI 한 노드 | [`02_openai_graph.py`](examples/02_openai_graph.py) | 01에서 모델 관련 줄(import, 키 이름, 모델 생성)만 OpenAI로 바꿉니다. | OpenAI |
| 03 if 분기 | [`03_branch_graph.py`](examples/03_branch_graph.py) | 질문에 “코드”가 있는지 `if`로 판단해 두 노드 중 하나로 갑니다. | 없음 |
| 04 LLM이 판단하는 분기 | [`04_llm_router_graph.py`](examples/04_llm_router_graph.py) | 03의 `if` 판단을 Claude의 분류로 바꿉니다. | Anthropic |
| 05 분기마다 다른 모델 파이프라인 | [`05_llm_router_chains.py`](examples/05_llm_router_chains.py) | 04의 답변 노드가 정해진 문장 대신 파이프라인을 실행합니다. `general`은 OpenAI, `coding`은 Claude가 답합니다. | 둘 다 |
| `graph.py` 완성품 | [`graph.py`](graph.py) | 분기를 두 번 하고 JSON 답변과 오류 처리를 더합니다. 모델은 Claude를 씁니다. | Anthropic |

위의 설치를 마친 뒤 이 폴더에서 실행하세요.

```powershell
.\.venv\Scripts\python.exe examples\01_claude_graph.py
.\.venv\Scripts\python.exe examples\02_openai_graph.py
.\.venv\Scripts\python.exe examples\03_branch_graph.py
.\.venv\Scripts\python.exe examples\04_llm_router_graph.py
.\.venv\Scripts\python.exe examples\05_llm_router_chains.py
```

02와 05는 `.env`의 `OPENAI_API_KEY=` 뒤에 본인 OpenAI 키도 넣어야 합니다. 예전에 만든 `.env`에 이 줄이 없으면 새로 추가하세요. 05는 OpenAI 키가 없어도 `coding` 질문에는 Claude가 답하고 `general` 질문에는 키를 넣으라는 안내가 나옵니다. 설치를 예전에 마쳤다면 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`를 한 번 더 실행하세요.

### 완성품 읽기

먼저 화면에서 `ask`를 호출하는 줄과 두 조건부 엣지를 찾으세요. 그다음 노드가 State(공유 데이터)에 어떤 값을 넣는지 보고, 화면이 그 값을 어떻게 쓰는지 확인하세요.

| 파일 | 줄 | 역할 |
| --- | --- | --- |
| `app.py` | [9–18행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/app.py#L9-L18) | **답변 받기**를 누르면 `ask(question)`을 호출하고 결과를 `st.session_state.result`에 저장합니다. |
| `graph.py` | [178–186행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L178-L186) | `ask`가 질문 양쪽의 공백을 지우고 `question`을 첫 State에 담아 그래프를 실행합니다. |
| `graph.py` | [163–175행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L163-L175) | `START`에서 `classify`로 갑니다. 두 `add_conditional_edges`가 각각 `topic`과 `format`을 읽고 해당 라벨에 연결된 노드를 고릅니다. |
| `graph.py` | [86–112행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L86-L112) | `classify`는 `topic`에 `general` 또는 `coding`을 넣습니다. `general`일 때만 `decide_format`이 `format`에 `text` 또는 `json`을 넣습니다. 두 노드는 `StrOutputParser`로 모델의 라벨을 읽습니다. |
| `graph.py` | [114–138행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L114-L138) | `answer_text`와 `answer_code`는 `StrOutputParser`로 읽은 문자열을 `answer`에 넣습니다. `answer_json`은 JSON 원문 문법을 확인하고 `JsonOutputParser`로 읽은 뒤 `category`와 `name`을 검사해 `items`에 목록을 넣습니다. |
| `graph.py` | [141–154행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L141-L154), [189–192행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L189-L192) | 노드에 들어갈 때마다 `steps`에 이름을 하나씩 기록합니다. `run_summary`는 그 앞뒤에 `START`와 `END`를 붙이고 `steps`의 길이를 모델 호출 횟수로 표시합니다. |
| `app.py` | [22–39행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/app.py#L22-L39) | 저장한 결과에서 실행 경로를 보여 줍니다. `items`가 있으면 분류 필터, 표, JSON을 표시하고 글·코드 응답은 `answer`를 Markdown으로 표시합니다. |
| `graph.py` | [195–214행](https://github.com/DevYeop/ai15-student-demos/blob/37afcd6c4c5dff7af0a4732337977f3ea81a36e6/demos/week-01-thursday-langgraph/graph.py#L195-L214) | 터미널에서 시작할 때는 `main`이 같은 `ask`를 호출합니다. 경로를 출력한 뒤 `items`가 있으면 JSON을, 글·코드 응답이면 `answer`를 출력합니다. |

LLM은 `general`이나 `json` 같은 라벨을 고릅니다. LangGraph는 `add_conditional_edges`에 적힌 연결표에서 그 라벨을 찾아 다음 노드를 실행합니다. 아래 도식은 성공 경로를 보여 줍니다. 두 판단 노드에서 오류가 나면 엣지는 `stop`을 골라 `END`로 보냅니다.

```mermaid
flowchart TD
    submit["app.py · 답변 받기"] --> ask["ask · question 입력"]
    ask --> start(["START"])
    start --> classify["classify · topic 저장"]
    classify -->|general| format["decide_format · format 저장"]
    classify -->|coding| code["answer_code · answer 저장"]
    format -->|text| text["answer_text · answer 저장"]
    format -->|json| json["answer_json · items 저장"]
    code --> done(["END"])
    text --> done
    json --> done
    done --> view["app.py · 실행 경로와 결과 표시"]
```

“저녁 메뉴 추천해 줘. 한식·중식·일식으로 골라 볼래.”를 보내고 `general → json`을 따라가 보세요. 화면에 `classify → decide_format → answer_json`과 모델 호출 3회가 나옵니다. **분류로 골라 보기**에서 한식만 고르면 표만 바뀝니다. 앱은 세션에 저장한 `items`를 쓰므로 필터를 바꿀 때 추가 모델 호출은 0회입니다. **JSON 보기**에서는 처음 받은 전체 `items`를 확인할 수 있어요.

이어서 “Python으로 CSV 읽는 코드를 보여줘.”를 보내세요. `coding`에서 바로 `answer_code`로 이어집니다. 화면에 `classify → answer_code`와 모델 호출 2회가 나오고, `answer`의 설명과 코드 블록이 표시됩니다.

## API 키 없이 테스트하기

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

테스트는 모의 모델을 사용해 질문마다 답변 노드가 하나만 실행되는지 확인합니다. 잘못된 분류와 JSON, 화면에서 분류를 바꿨을 때 모델을 다시 호출하는지도 검사합니다. [LangGraph 공식 조건부 연결 문서](https://docs.langchain.com/oss/python/langgraph/graph-api#conditional-edges)

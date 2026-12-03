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

`graph.py`가 어렵게 느껴지면 `examples/`의 예제를 01번부터 차례로 읽고 실행해 보세요. 각 파일은 바로 앞 파일에서 조금만 바뀝니다. 01~03은 평범한 함수만으로 LangGraph의 연결, 분기, 반복을 보여 주고 04부터는 노드 안에 LangChain 체인을 넣습니다. 그림의 실선은 항상 가는 길이고 점선은 라우터가 고르는 길입니다.

위의 설치를 마친 뒤 이 폴더에서 실행하세요. 04~09는 API를 호출합니다. 05, 07, 08을 실행하려면 `.env`의 `OPENAI_API_KEY=` 뒤에 OpenAI 키도 넣어야 합니다. 예전에 만든 `.env`에 이 줄이 없으면 새로 추가하세요. 설치를 예전에 마쳤다면 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`를 한 번 더 실행하세요.

#### LangGraph의 State · Node · Edge

```mermaid
flowchart LR
    state["State<br/>함께 쓰는 값 상자<br/>question · answer · count"] --> node["Node<br/>값을 읽고<br/>바뀐 값만 돌려주는 함수"]
    node -->|"Edge · 다음에 갈 길"| next["다음 노드"]
    node -.->|"조건부 Edge"| alternate["다른 노드"]
```

#### 01 함수 노드 두 개 잇기 · 키 없음

```mermaid
flowchart LR
    start(["START"]) --> a["node_a"] --> b["node_b"] --> done(["END"])
```

[`01_function_nodes.py`](examples/01_function_nodes.py)는 State(노드끼리 주고받는 값)를 정하고 평범한 함수 두 개를 순서대로 잇습니다. `node_a`가 `answer`를 채우고 `node_b`가 `count`를 1 올립니다.

```powershell
.\.venv\Scripts\python.exe examples\01_function_nodes.py
```

#### 02 if로 분기하기 · 키 없음

```mermaid
flowchart LR
    start(["START"]) -.->|"coding: 질문에 '코드' 있음"| coding["coding"]
    start -.->|"general: 없음"| general["general"]
    coding --> done(["END"])
    general --> done
```

[`02_if_branch.py`](examples/02_if_branch.py)에서는 `router` 함수가 질문에 "코드"가 있는지 `if`로 확인합니다. `add_conditional_edges`는 `router`가 돌려준 이름을 보고 두 노드 중 하나로만 보냅니다. 질문 두 개가 서로 다른 노드를 지납니다.

```powershell
.\.venv\Scripts\python.exe examples\02_if_branch.py
```

#### 03 count가 3이 될 때까지 반복하기 · 키 없음

```mermaid
flowchart LR
    start(["START"]) --> a["node_a"] --> b["node_b · count + 1"] --> check{"count ≥ 3?"}
    check -.->|"True"| done(["END"])
    check -.->|"False"| a
    linkStyle 3 stroke:#2e9b53,stroke-width:2.5px
    linkStyle 4 stroke:#c77327,stroke-width:2.5px
```

[`03_count_loop.py`](examples/03_count_loop.py)는 01의 그래프에서 마지막 엣지만 조건부 엣지로 바꿉니다. `count`가 3보다 작으면 `node_a`로 돌아갑니다. `node_a`가 실행 횟수를 출력하므로 세 번 도는 모습이 터미널에 보입니다.

```powershell
.\.venv\Scripts\python.exe examples\03_count_loop.py
```

#### LangGraph와 LangChain은 무엇이 다른가

```mermaid
flowchart TB
    subgraph chainFlow ["LangChain · LCEL Pipeline"]
        direction LR
        input["Input · 사용자 입력"] --> prompt["Prompt · 템플릿"] --> model["Model · LLM 호출"] --> parser["Parser · 출력 변환"]
    end
    subgraph graphFlow ["LangGraph · 분기와 반복"]
        direction LR
        start(["START"]) --> generate["답변 생성"] --> evaluate["답변 검증"]
        evaluate -.->|"검증 성공"| done(["END"])
        evaluate -.->|"검증 실패"| generate
    end
    chainFlow ~~~ graphFlow
    linkStyle 5 stroke:#2e9b53,stroke-width:2.5px
    linkStyle 6 stroke:#c77327,stroke-width:2.5px
    class model llm
    classDef llm fill:#152c29,stroke:#6bb9a0,color:#ecf9f2,stroke-width:2px
```

LangChain에서는 LCEL의 파이프 연산자 `|`로 부품을 잇습니다. 04에서는 `prompt | model | parser` 체인을 `node_a` 안에 넣습니다. 08에서는 LangGraph가 그림처럼 답변을 다시 만들지 정하고, 세 번 만들면 검증 결과와 관계없이 멈춥니다.

#### 04 node_a 몸통을 Claude 체인으로 바꾸기 · Anthropic 키

```mermaid
flowchart LR
    subgraph a ["node_a · LangChain 체인"]
        prompt["prompt"] --> model["ChatAnthropic"] --> parser["StrOutputParser"]
    end
    start(["START"]) --> a --> b["node_b"] --> done(["END"])
```

[`04_claude_chain_node.py`](examples/04_claude_chain_node.py)를 01과 비교해 보세요. import 몇 줄과 `load_dotenv()`가 늘었고 `node_a`의 몸통만 `prompt | ChatAnthropic(...) | StrOutputParser()` 체인을 부르는 세 줄로 바뀌었습니다. 연결 코드는 한 글자도 바뀌지 않았습니다.

```powershell
.\.venv\Scripts\python.exe examples\04_claude_chain_node.py
```

#### 05 같은 체인에서 모델만 OpenAI로 바꾸기 · OpenAI 키

```mermaid
flowchart LR
    subgraph a ["node_a · LangChain 체인"]
        prompt["prompt"] --> model["ChatOpenAI"] --> parser["StrOutputParser"]
    end
    start(["START"]) --> a --> b["node_b"] --> done(["END"])
```

[`05_openai_chain_node.py`](examples/05_openai_chain_node.py)는 04에서 import 한 줄과 모델 한 줄만 `ChatOpenAI(model="gpt-4.1-mini")`로 바꿉니다. 체인의 부품은 이렇게 하나씩 갈아끼울 수 있습니다.

```powershell
.\.venv\Scripts\python.exe examples\05_openai_chain_node.py
```

#### 06 if 대신 LLM이 분기를 판단하기 · Anthropic 키

```mermaid
flowchart LR
    start(["START"]) -.->|"coding: Claude 판단"| coding["coding"]
    start -.->|"general: Claude 판단"| general["general"]
    coding --> done(["END"])
    general --> done
```

[`06_llm_router.py`](examples/06_llm_router.py)는 02에서 `router` 몸통만 바꿉니다. `if` 대신 Claude가 질문을 읽고 `coding`이나 `general` 한 단어로 답합니다. "코드"라는 글자를 찾는 대신 질문의 뜻을 보고 고릅니다. 답변 노드는 02처럼 정해진 문장을 돌려줍니다.

```powershell
.\.venv\Scripts\python.exe examples\06_llm_router.py
```

#### 07 갈래마다 다른 모델로 답하기 · 두 키 모두

```mermaid
flowchart LR
    start(["START"]) -.->|"coding: Claude 판단"| coding["coding · Claude 체인"]
    start -.->|"general: Claude 판단"| general["general · OpenAI 체인"]
    coding --> done(["END"])
    general --> done
```

[`07_two_model_router.py`](examples/07_two_model_router.py)는 06에서 답변 노드 두 개만 체인으로 바꿉니다. `general`은 OpenAI가, `coding`은 Claude가 답합니다. 답 앞에는 어느 모델이 답했는지 표시합니다.

```powershell
.\.venv\Scripts\python.exe examples\07_two_model_router.py
```

#### 08 답을 만들고 검사해서 다시 만들기 · OpenAI 키

```mermaid
flowchart LR
    start(["START"]) --> generate["generate · 답변 생성"] --> evaluate["evaluate · 답변 검증"]
    evaluate -.->|"검증 성공 또는 3회"| done(["END"])
    evaluate -.->|"검증 실패 · 3회 미만"| generate
    linkStyle 2 stroke:#2e9b53,stroke-width:2.5px
    linkStyle 3 stroke:#c77327,stroke-width:2.5px
```

[`08_generate_evaluate_loop.py`](examples/08_generate_evaluate_loop.py)는 03의 반복을 LLM 두 번으로 바꿉니다. `generate`가 답을 만들고 `evaluate`가 검사합니다. 정확하고 예시 코드가 있으면 `PASS`만 쓰고 부족하면 개선사항을 씁니다. `router`는 통과했거나 세 번 만들었으면 끝내고 아니면 개선사항을 들고 `generate`로 돌아갑니다. 처음에는 한 문장으로 답하게 했으므로 보통 두 번째 답에서 통과합니다.

```powershell
.\.venv\Scripts\python.exe examples\08_generate_evaluate_loop.py
```

#### 09 SQLite에서 찾아보고 분기하기 · Anthropic 키

```mermaid
flowchart LR
    start(["START"]) --> search["search · SQLite FAQ 검색"]
    search -.->|"찾음"| withdb["answer_with_db · 찾은 내용으로 답"]
    search -.->|"못 찾음"| llm["answer_llm · LLM이 그냥 답"]
    withdb --> done(["END"])
    llm --> done
```

[`09_sqlite_router.py`](examples/09_sqlite_router.py)는 메모리 DB(`sqlite3.connect(":memory:")`)에 수업 FAQ 세 줄을 넣습니다. `search` 노드가 질문으로 DB를 찾고 찾으면 그 내용을 프롬프트에 넣어 답합니다. 이것이 작은 RAG입니다. 못 찾으면 LLM이 그냥 답합니다. 다음 주 RAG에서는 이 DB 검색이 벡터 검색으로 바뀝니다.

```powershell
.\.venv\Scripts\python.exe examples\09_sqlite_router.py
```

#### 완성품 `graph.py`

[`graph.py`](graph.py)는 06·07처럼 LLM이 판단하는 분기를 두 번 이어 붙이고, JSON 답변과 오류 처리를 더합니다. 모델은 Claude를 씁니다. 아래 **완성품 읽기**에서 줄 단위로 따라가 보세요.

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

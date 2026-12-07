# 2주차 월요일 RAG 첫 실습

모델에게 “수업료를 돌려받으려면 어떻게 해야 하나요?”라고 물어봅니다. 수업 안내를 함께 주면 모델이 답을 낼 근거가 생깁니다. 이 실습에서는 RAG의 세 단계인 **찾기 → 붙이기 → 답하기**를 코드로 하나씩 실행합니다.

[`examples/faq.py`](examples/faq.py)의 FAQ 10개는 실습용으로 만든 가상 수업 안내입니다. 환불과 과제 마감 등 실제 과정의 운영 안내는 공식 공지에서 확인하세요.

## 01~04 · 문장을 벡터로 바꿔 검색하기

긴 문서는 주제별로 조각(청크)을 내면 질문과 관련된 부분만 찾기 쉽습니다. 이번 실습에서는 FAQ 한 항목을 조각 하나로 봅니다. `text-embedding-3-small`은 글을 벡터로 바꿉니다. 방향이 비슷한 두 벡터는 코사인 유사도가 1에 가까워집니다. [OpenAI 임베딩 문서](https://developers.openai.com/api/docs/guides/embeddings)

```mermaid
flowchart LR
    A["01 문장 한 개"] --> B["임베딩<br/>숫자 목록 만들기"]
    B --> C["02 문장 세 개<br/>코사인 유사도 비교"]
    C --> D["03 질문의 ‘돌려받’"] --> E["같은 글자가 없어<br/>‘환불’ FAQ를 놓침"]
    D --> F["04 질문과 FAQ를 벡터로"] --> G["뜻이 비슷한<br/>‘환불’ FAQ를 찾음"]
```

주문번호나 상품코드처럼 정확한 글자가 중요할 때는 키워드 검색이 유용합니다. 표현이 달라도 뜻이 비슷한 문서를 찾을 때는 벡터를 비교하는 시맨틱 검색이 잘 맞습니다.

## 05~06 · 찾은 근거로 답하기

주문이나 출석 기록은 보통 관계형 데이터베이스(RDB)에 저장하고 주문번호나 교육생 번호로 조회합니다. Chroma 같은 벡터 데이터베이스는 문서 벡터를 저장하고 질문 벡터와 가까운 문서를 찾을 때 씁니다.

05에서는 문서 벡터를 목록에 둡니다. 06에서는 Chroma에 문서와 벡터를 함께 저장해 다음 실행에서도 읽습니다. Chroma의 코사인 거리를 `1 - 거리`로 바꾸면 05의 코사인 유사도와 같은 기준으로 비교할 수 있습니다. [Chroma 거리 설정 문서](https://docs.trychroma.com/docs/collections/configure)

05~07은 검색 점수가 0.40 이상일 때 `answer_from_doc`에 문서와 질문을 건넵니다. 이 함수는 목요일과 같은 방식으로 프롬프트, Claude, 답변에서 글을 꺼내는 파서를 연결합니다. [공통 답변 코드](examples/rag_answer.py)

```mermaid
flowchart TB
    subgraph prep["준비할 때"]
        D["FAQ 10개"] --> E["문서 임베딩"] --> S["05 목록 · 06 Chroma"]
    end
    subgraph ask["질문할 때"]
        Q["질문"] --> V["질문 임베딩"] --> R["찾기<br/>가장 비슷한 문서 1개"]
        R --> C{"유사도가 0.40 이상인가?"}
        C -->|"예"| P["붙이기<br/>문서와 질문을 함께 보냄"] --> A["답하기<br/>Claude가 문서를 보고 답함"]
        C -->|"아니요"| N["자료에 없어요."]
    end
    S -.-> R
```

`0.40`은 이 FAQ와 두 예시 질문에 맞춘 실습 기준입니다. 문서나 임베딩 모델을 바꾸면 맞는 질문과 관련 없는 질문을 다시 넣어 점수를 비교해 보세요. `examples/faq.py`의 `QUESTIONS`에서 질문을 바꿀 수 있습니다. 06에서 FAQ도 바꿨다면 `.chroma` 폴더 이름을 `.chroma-backup` 등으로 바꾼 뒤 다시 실행하면 새 문서로 검색합니다.

## 07 · 목요일 LangGraph에 연결하기

목요일 09에서 `search`가 SQLite 키워드 검색을 했습니다. 07은 같은 위치에 05의 벡터 검색을 넣고, 찾은 문서가 있는지에 따라 답변 경로를 고릅니다.

```mermaid
flowchart LR
    subgraph before["목요일 09"]
        S1["START"] --> K["search<br/>SQLite 키워드 검색"]
        K -->|"찾음"| A1["DB 문서를 보고 답함"]
        K -->|"못 찾음"| L["LLM에 질문을 바로 보냄"]
    end
    subgraph after["월요일 07"]
        S2["START"] --> V["search<br/>벡터 검색"]
        V -->|"근거 있음"| A2["answer_with_docs"] --> Z["END"]
        V -->|"근거 부족"| N["answer_unknown"] --> Z
    end
```

## Python 3.11로 설치하기

저장소 루트에서 `cd demos/week-02-monday-rag`로 이동합니다. 실습 폴더에 Python 3.11 가상환경 `.venv`를 만들고 패키지를 설치합니다. 같은 폴더에 Python 3.11 `.venv`가 있다면 설치 명령부터 실행하세요.

| 터미널 | 가상환경 만들기 | 패키지 설치 |
| --- | --- | --- |
| Windows PowerShell | `py -3.11 -m venv .venv` | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| macOS | `python3.11 -m venv .venv` | `./.venv/bin/python -m pip install -r requirements.txt` |

Claude Code에서는 저장소 루트와 실습 폴더에서 `/setup-monday-rag-env`로 설치 도움을 받을 수 있습니다. [설치 스킬](.claude/skills/setup-monday-rag-env/SKILL.md)

### 키 없이 설치 확인하기

Windows에서는 `.\.venv\Scripts\python.exe examples/03_keyword_search.py`, macOS에서는 `./.venv/bin/python examples/03_keyword_search.py`를 실행합니다. `돌려받`으로 검색하면 `[]`가 나오고, `환불`로 검색하면 FAQ 한 줄이 나옵니다.

### API 키 연결하기

| 예제 | 필요한 API 키 |
| --- | --- |
| 03 | 키 없이 실행 |
| 01·02·04 | `OPENAI_API_KEY` · `text-embedding-3-small`로 문장과 문서를 벡터로 바꿈 |
| 05~07 | `OPENAI_API_KEY` · 임베딩 / `ANTHROPIC_API_KEY` · Claude Haiku 4.5로 답변 생성 |

실습 폴더에 `.env`가 없을 때만 아래 명령으로 만듭니다. `.env`를 열고 실행할 예제에 필요한 항목의 `=` 뒤에 자신의 키를 입력하세요. 이미 `.env`가 있으면 기존 값을 보관하고 빠진 항목만 추가하세요. 실제 키는 채팅이나 GitHub에 올리지 마세요. [OpenAI 임베딩 문서](https://developers.openai.com/api/docs/guides/embeddings) · [Claude Haiku 4.5 모델 문서](https://platform.claude.com/docs/en/models/haiku-4-5/overview)

```powershell
# Windows PowerShell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

```bash
# macOS
test -f .env || cp .env.example .env
```

### 예제 실행하기

03번을 실행할 때 쓴 명령에서 `examples/03_keyword_search.py`를 원하는 예제 경로로 바꿉니다. 각 예제는 앞 번호를 실행하지 않아도 동작합니다.

| 예제 | 실행 결과에서 볼 것 |
| --- | --- |
| [01_embedding.py](examples/01_embedding.py) | 숫자 1,536개 중 앞의 다섯 개 |
| [02_cosine_similarity.py](examples/02_cosine_similarity.py) | ‘돈 돌려받고 싶어요’가 ‘오늘 날씨 좋네요’보다 높은 점수 |
| [03_keyword_search.py](examples/03_keyword_search.py) | 같은 뜻이어도 ‘돌려받’으로는 검색 결과가 비어 있음 |
| [04_semantic_search.py](examples/04_semantic_search.py) | 같은 질문에서 ‘환불’ FAQ가 검색 1위 |
| [05_rag.py](examples/05_rag.py) | 수업 포털의 환불 신청 메뉴와 신청 기한을 답변. 목성 질문에는 `자료에 없어요.` |
| [06_chroma.py](examples/06_chroma.py) | 첫 실행에서 `.chroma`에 문서 10개 저장. 두 번째 실행에서 10개를 재사용하고 같은 두 질문에 답변 |
| [07_langgraph_rag.py](examples/07_langgraph_rag.py) | 근거가 있으면 `answer_with_docs`, 유사도가 낮으면 `answer_unknown`으로 이동 |

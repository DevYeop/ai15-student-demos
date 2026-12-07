# 2주차 월요일 · NotebookLM에서 첫 RAG까지

지난주에는 LangChain으로 프롬프트 → 모델 → 출력을 연결하고, LangGraph에서 노드를 이어 작업을 분기하거나 반복했습니다. 오늘은 익숙한 답변 앞에 **질문에 맞는 자료를 찾는 단계**를 붙입니다.

> 제가 낸 수업료를 돌려받으려면 어떻게 해야 하나요?
>
> 실습용 가상 FAQ · 환불 신청은 첫 수업 전날 오후 6시까지 수업 포털의 환불 신청 메뉴에서 받습니다.

안내문을 읽고 어디서, 언제까지 신청하는지 답해 보세요. 질문만 받은 LLM은 가상 공지를 모르므로 모른다고 하거나 그럴듯한 기한을 추측할 수 있습니다. 안내문을 함께 주면 모델이 답을 확인할 원문이 생깁니다.

## 수업 순서

```mermaid
flowchart LR
    A["지난주 회고"] --> B["질문만 받으면?"] --> C["청크·벡터·유사도"]
    C --> D["NotebookLM 인용"] --> E["Claude 입력 비교"]
    E --> F["키워드·시맨틱 검색"] --> G["벡터 저장소"] --> H["FAQ 10개 PoC"]
```

## 청크에서 유사도까지

문서를 뜻이 통하는 단위로 나눈 조각을 **청크**라고 합니다. 가상 FAQ는 한 항목이 청크 하나입니다. **임베딩**은 글을 숫자 목록인 **벡터**로 바꾸는 방법입니다. 이렇게 글을 벡터로 바꾸는 일을 **벡터화**라고 부릅니다. 같은 모델로 질문과 청크를 바꿔 두 벡터의 방향을 비교합니다. **코사인 유사도**는 방향이 비슷할수록 1에 가까워집니다. 01에서 문장 하나를 바꾼 숫자 1,536개 중 앞의 다섯 개를 확인하고, 02에서는 환불 질문에 환불 표현과 날씨 표현 중 어느 쪽 점수가 높을지 예상해 보세요.

## NotebookLM에서 인용 확인하기

NotebookLM은 Google 도움말에서 Gemini Notebook으로 안내합니다.

1. [NotebookLM](https://notebook.google.com/)에서 새 노트북을 엽니다.
2. **소스 추가**에서 [실습용 FAQ 10개](faq-notebooklm.txt)를 텍스트 파일로 올리거나 내용을 복사해 붙여넣습니다.
3. “제가 낸 수업료를 돌려받으려면 어떻게 해야 하나요?”를 입력한 뒤 답변에 달린 인용을 클릭합니다.
4. 원문에서 **수업 포털의 환불 신청 메뉴**와 **첫 수업 전날 오후 6시**를 찾아 답변과 대조합니다. 짧은 자료는 인용을 열면 문서 전체가 표시될 수 있습니다.

[Google · 소스 추가](https://support.google.com/gemininotebook/answer/16215270?hl=ko) · [Google · 채팅과 인용](https://support.google.com/gemininotebook/answer/16179559?hl=ko)

## 같은 질문, 두 가지 입력

**RAG**는 **Retrieval-Augmented Generation**의 약자입니다. 관련 자료를 찾아(Retrieval) 질문에 붙이고(Augmented) 모델이 읽고 답합니다(Generation). 생성할 때 모델이 읽을 입력을 보강합니다. 모델의 파라미터는 그대로입니다. 답은 검색한 원문이 질문을 얼마나 잘 뒷받침하느냐에 따라 달라집니다.

| 질문만 담은 입력 | 찾은 청크와 질문을 함께 담은 입력 |
|---|---|
| 제가 낸 수업료를 돌려받으려면 어떻게 해야 하나요? | 자료 · 환불 신청은 첫 수업 전날 오후 6시까지 수업 포털의 환불 신청 메뉴에서 받습니다.<br>질문 · 제가 낸 수업료를 돌려받으려면 어떻게 해야 하나요? |

## 키워드 검색과 시맨틱 검색

같은 환불 질문과 FAQ 10개를 사용합니다. 키워드 검색에서 `돌려받`은 결과가 비고 `환불`은 한 줄이 나옵니다. 시맨틱 검색은 질문과 청크의 뜻을 비교해 점수 순으로 보여 줍니다. FAQ에 없는 목성 질문에도 1위는 나옵니다. 1위 문서에 답을 뒷받침할 내용이 있는지 살펴보세요.

## 임베딩 모델과 벡터 저장소

임베딩 모델은 글을 숫자 목록으로 바꿉니다. 벡터 저장소는 문서와 벡터를 저장하고 질문 벡터와 가까운 후보를 찾아 줍니다. `pgvector`는 PostgreSQL에 벡터 검색을 더하는 확장입니다. 이번 PoC에서는 FAQ 10개를 리스트에 두고 직접 비교합니다. [pgvector 공식 문서](https://github.com/pgvector/pgvector#querying)

## FAQ 10개 PoC

개념과 NotebookLM을 먼저 살핀 뒤, 코드 실습은 **01 → 02 → 03 → 04 → 05** 순서로 실행합니다. [설치](#python-311로-설치하기) · [API 키](#api-키-연결하기) · [실행 명령](#예제-실행하기)

| 파일 | 화면에서 확인할 것 |
|---|---|
| [01_embedding.py](examples/01_embedding.py) | 문장 하나를 바꾼 숫자 1,536개 중 앞의 다섯 개 |
| [02_cosine_similarity.py](examples/02_cosine_similarity.py) | ‘환불하고 싶어요’와 비교해 ‘돈 돌려받고 싶어요’가 ‘오늘 날씨 좋네요’보다 높은 점수 |
| [03_keyword_search.py](examples/03_keyword_search.py) | `돌려받`은 `[]`, `환불`은 FAQ 한 줄 |
| [04_semantic_search.py](examples/04_semantic_search.py) | 같은 환불 질문의 검색 1위 원문과 점수 |
| [05_first_rag.py](examples/05_first_rag.py) | 질문만 담은 입력, 검색 1위 원문, Claude에 보낸 입력, 답변 |

05는 FAQ 10개를 한 번 임베딩하고, 다음 질문에서는 질문 벡터만 새로 만듭니다. 1위 점수가 0.40 이상이면 원문 한 조각과 질문을 Claude Haiku 4.5에 보냅니다. 0.40 미만이면 Claude를 부르기 전에 “자료에 없어요.”라고 응답합니다. 점수가 충분해도 찾은 글에서 답을 확인할 수 없다면 같은 문구로 답하도록 요청합니다. 0.40은 이번 실습 기준입니다.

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
| 05 | `OPENAI_API_KEY` · 임베딩 / `ANTHROPIC_API_KEY` · Claude Haiku 4.5로 답변 생성 |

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

설치 확인에 쓴 명령에서 `examples/03_keyword_search.py`를 아래 파일 경로로 바꿔 실행합니다. 각 파일은 따로 실행할 수 있습니다.

```text
examples/01_embedding.py
examples/02_cosine_similarity.py
examples/03_keyword_search.py
examples/04_semantic_search.py
examples/05_first_rag.py
```

04의 기본 질문은 첫 화면과 같은 환불 질문입니다. 05 맨 위의 `questions`에는 환불 질문과 목성 질문이 들어 있습니다. 같은 파일에서 검색, 입력 만들기, Claude 호출을 차례로 따라가 보세요.

# 2주차 월요일 RAG 첫 실습

> 제가 낸 수업료를 돌려받으려면 어떻게 해야 하나요?
>
> 실습용 가상 FAQ · 환불 신청은 첫 수업 전날 오후 6시까지 수업 포털의 환불 신청 메뉴에서 받습니다.

안내문을 읽고 어디서, 언제까지 신청하는지 답해 보세요. 이 한 줄과 질문을 Claude에 같이 보내면 Claude도 답할 수 있습니다. FAQ가 10개라면 프로그램은 어느 줄을 골라야 할까요? 문서를 **찾고**, 질문에 **붙이고**, 모델이 읽고 **답하는** 흐름을 RAG(검색 증강 생성)라고 부릅니다.

## 첫 RAG 실습 순서

```mermaid
flowchart LR
    A["환불 FAQ 읽기"] --> B["03 키워드 검색"] --> C["01 임베딩"]
    C --> D["02 유사도 비교"] --> E["04 검색 1위"] --> F["05 Claude 답변"]
```

파일 번호는 그대로 두고 아래 순서대로 실행합니다. [설치](#python-311로-설치하기) · [API 키](#api-키-연결하기) · [실행 명령](#예제-실행하기)

| 파일 | 화면에서 확인할 것 | 다음 질문 |
|---|---|---|
| [03_keyword_search.py](examples/03_keyword_search.py) | `돌려받`은 `[]`, `환불`은 FAQ 한 줄 | 글자가 달라도 비슷한 뜻을 찾을 수 있을까요? |
| [01_embedding.py](examples/01_embedding.py) | 문장 하나를 바꾼 숫자 1,536개 중 앞의 다섯 개 | 숫자 목록 두 개는 어떻게 비교할까요? |
| [02_cosine_similarity.py](examples/02_cosine_similarity.py) | ‘환불하고 싶어요’를 기준으로 ‘돈 돌려받고 싶어요’와 ‘오늘 날씨 좋네요’의 점수 비교 | 이 점수로 FAQ 10개를 줄 세우면 어떤 문서가 1위일까요? |
| [04_semantic_search.py](examples/04_semantic_search.py) | 첫 화면과 같은 환불 질문의 검색 1위와 점수 | FAQ에 없는 질문에도 1위가 나올까요? |
| [05_rag.py](examples/05_rag.py) | 환불 답변에는 신청 메뉴와 기한, 목성 질문에는 ‘자료에 없어요.’ | 처음에 직접 읽은 답과 Claude의 답을 비교해 보세요. |

### 검색 1위로 답할 수 있을까요?

04는 FAQ에 목성 안내가 없어도 점수가 가장 높은 문서를 보여 줍니다. 05는 1위 점수가 0.40 미만이면 Claude를 부르기 전에 “자료에 없어요.”라고 답합니다. 0.40 이상이면 문서와 질문을 Claude에 보내고, 문서에 답을 뒷받침할 내용이 없을 때도 같은 문구로 답하도록 안내합니다. 0.40은 이 FAQ에 맞춘 실습 기준입니다. [공통 답변 코드](examples/rag_answer.py)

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

03을 실행한 명령에서 `examples/03_keyword_search.py`를 아래 파일 경로로 바꿔 실행합니다. 각 파일은 따로 실행할 수 있습니다.

```text
examples/03_keyword_search.py
examples/01_embedding.py
examples/02_cosine_similarity.py
examples/04_semantic_search.py
examples/05_rag.py
```

04의 기본 질문은 첫 화면과 같은 환불 질문입니다. 05는 `examples/faq.py`에 있는 환불 질문과 목성 질문을 차례로 실행합니다.

## 확장 · 강사 시연

1. **청크**. FAQ 한 항목이 문서 조각 한 개입니다. 긴 문서는 주제별로 나누면 필요한 부분을 찾기 쉽습니다.
2. **관계형 DB와 벡터 DB**. 주문번호로 주문을 찾을 때는 값으로 비교하고, 뜻이 가까운 안내를 찾을 때는 벡터로 비교합니다.
3. **하이브리드 검색**. 상품코드처럼 글자가 정확해야 하면 키워드 검색을 씁니다. 뜻을 비교하는 시맨틱 검색의 결과와 함께 쓸 수도 있습니다.
4. **[06_chroma.py](examples/06_chroma.py)**. 첫 실행에서 `.chroma`에 FAQ 10개를 저장하고 두 번째 실행에서 다시 읽는지 확인합니다. 코사인 거리를 `1 - 거리`로 바꾸면 05의 유사도 점수와 같은 기준이 됩니다. FAQ를 바꿨다면 `.chroma` 폴더 이름을 `.chroma-backup` 등으로 바꾸고 다시 실행하세요. [Chroma 거리 설정 문서](https://docs.trychroma.com/docs/collections/configure)
5. **[07_langgraph_rag.py](examples/07_langgraph_rag.py)**. 목요일 09의 SQLite 키워드 검색을 벡터 검색으로 바꿉니다. 환불은 `answer_with_docs`, 점수가 낮은 목성 질문은 `answer_unknown`으로 이동하는지 확인합니다.

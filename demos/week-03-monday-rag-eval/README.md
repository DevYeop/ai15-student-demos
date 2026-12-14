# 문서·음성 RAG

PDF·TXT·MD 문서와 WAV·MP3·M4A·WEBM 음성을 받습니다. 문서는 텍스트를 읽고, 음성은 OpenAI로 전사합니다. 둘 다 청크로 잘라 E5 벡터와 권한을 SQLite에 저장합니다. 이 실습의 PDF는 텍스트를 선택할 수 있는 PDF를 사용합니다.

## 실행

Python 3.13과 Node.js 24를 준비하세요. 저장소를 받은 뒤 이 실습 폴더에서 실행합니다.

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci --prefix ../week-02-tuesday-pdf-rag
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe eval.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

`py -3.13`이 없으면 `python --version`이 3.13인지 확인하고 첫 줄의 `py -3.13`을 `python`으로 바꾸세요.

**macOS**

```shell
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci --prefix ../week-02-tuesday-pdf-rag
[ -f .env ] || cp .env.example .env
.venv/bin/python eval.py
.venv/bin/python -m streamlit run streamlit_app.py
```

E5와 BGE 모델은 첫 실행 때 내려받습니다. `eval.py`는 실제 검색을 실행하고 전사·초안·평가에 고정 응답을 쓰므로 키 없이 실행됩니다.

Streamlit에서 실제 답변을 만들려면 복사한 `.env`에 `ANTHROPIC_API_KEY`를 채우세요. 음성도 올리려면 `OPENAI_API_KEY`를 넣으세요. 코드는 실행 위치에 관계없이 실습 파일 옆의 `.env`를 읽습니다. 운영체제 환경변수에 값이 있으면 그 값이 우선합니다.

음성은 OpenAI 전사 API로, 질문과 검색된 청크는 Claude 답변·평가 API로 보냅니다. 가상 문서와 실습용 녹음으로 진행하세요.

| 역할 | 계정 | 비밀번호 |
| --- | --- | --- |
| 일반 직원 | `employee` | `employee-demo` |
| 인사팀 | `hr` | `hr-demo` |

1. 인사팀으로 로그인합니다. `samples/인사안내.txt`는 **전체**, `samples/연봉표.txt`는 **인사팀 전용**으로 저장합니다. 연봉표는 공개 봉급표를 권한 시연에 사용한 파일입니다. [인사혁신처 2026년 봉급표](https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/)
2. 두 계정으로 **“9급 1호봉의 연 기본급은 얼마예요?”**라고 질문합니다. 인사팀만 연봉표 청크가 후보에 들어갑니다.
3. **“9급 1호봉의 실제 실수령액은 얼마예요?”**를 물어 보류를 확인합니다. 음성은 “복지 상담은 월요일 오전입니다”를 녹음해 올린 뒤 상담 시간을 물어보면 됩니다.

| 파일 | 볼 부분 |
| --- | --- |
| `ingest.py` | LangGraph가 문서 추출·음성 전사를 나눈 뒤, 공통 청킹·저장으로 합침 |
| `rag.py` | SQL 권한 필터 → BM25·벡터 검색 → 순위 결합(RRF) → 관련성 재채점(BGE) |
| `providers.py` | OpenAI 전사, Claude 초안, Claude 평가 |
| `rag.py` | 청크 관련성·근거 충실도·질문 충족 검사. 최대 3회 시도 |
| `streamlit_app.py` | 로그인·자료 업로드·답변·출처·실행 기록 |
| `eval.py` | 실제 검색을 돌리며 재검색·재작성·보류를 고정 데이터로 검증 |

- [OpenAI 파일 전사](https://developers.openai.com/api/docs/guides/speech-to-text)
- [Claude 구조화 출력](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)

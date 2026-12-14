"""권한은 로그인으로 정하고, 평가에 통과한 답변만 화면에 표시합니다."""

from contextlib import closing
from pathlib import Path

import streamlit as st
from anthropic import APIError as ClaudeError
from openai import APIError as OpenAIError
from pdfminer.pdfexceptions import PDFException

from ingest import AUDIO, DOCUMENTS, input_graph
from providers import draft_answer, judge_answer, transcribe
from rag import answer_graph, embed, open_db

DB = Path(__file__).with_name("local-rag.sqlite3")
ACCOUNTS = {"employee": "employee-demo", "hr": "hr-demo"}

st.set_page_config(page_title="문서·음성 RAG")
st.title("문서·음성 RAG")

if "role" not in st.session_state:
    st.caption("실습 계정 · employee / employee-demo · hr / hr-demo")
    with st.form("login"):
        user = st.text_input("계정")
        password = st.text_input("비밀번호", type="password")
        login = st.form_submit_button("로그인")
    if login:
        if user in ACCOUNTS and ACCOUNTS[user] == password:
            st.session_state.role = user
            st.rerun()
        st.error("실습 계정을 확인하세요.")
    st.stop()

role = st.session_state.role
st.caption("인사팀" if role == "hr" else "일반 직원")
if st.button("로그아웃"):
    del st.session_state.role
    st.rerun()

with st.expander("자료 추가", expanded=True):
    st.caption("실습용 파일만 사용하세요. 음성은 OpenAI로, 답변에 쓰는 청크는 Claude로 전송됩니다.")
    upload = st.file_uploader("문서 또는 음성", type=sorted(DOCUMENTS | AUDIO))
    audience = st.selectbox("열람 권한", ["public", "hr"],
                            format_func={"public": "전체", "hr": "인사팀 전용"}.get) if role == "hr" else "public"
    save = st.button("청크로 저장", disabled=upload is None)
    if save:
        try:
            with closing(open_db(DB)) as db, st.spinner("텍스트를 읽고 E5로 벡터화하는 중"):
                result = input_graph(db, embed, transcribe).invoke(
                    {"filename": upload.name, "data": upload.getvalue(), "audience": audience}
                )
            st.success(f"청크 {result['count']}개를 확인했어요.")
        except (ValueError, PDFException) as error:
            st.error(str(error))
        except OpenAIError:
            st.error("음성 전사 API를 확인하세요.")

with st.form("ask"):
    question = st.text_input("질문", max_chars=300)
    submit = st.form_submit_button("질문하기", type="primary")

if submit and question.strip():
    try:
        with closing(open_db(DB)) as db, st.spinner("검색하고 답변을 평가하는 중"):
            result = answer_graph(db, draft_answer, judge_answer).invoke({"question": question.strip(), "role": role})
        st.subheader("답변")
        st.write(result["answer"])
        for source in result["sources"]:
            st.text(" · ".join(part for part in (source["filename"], source["location"], source["id"]) if part))
        with st.expander(f"검색과 평가 · {result.get('attempt', 0)}회 시도"):
            st.json(result.get("trace", []), expanded=False)
    except ValueError as error:
        st.error(str(error))
    except ClaudeError:
        st.error("Claude 답변·평가 API를 확인하세요.")

"""두 역할이 받는 검색 결과와 답변 출처를 나란히 시연합니다."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st
from payroll_runtime import start_runtime


@st.cache_resource
def api_port():
    # Streamlit이 화면을 다시 그려도 DB와 질문 서버는 한 번만 띄웁니다.
    return start_runtime()


def post(path, body, cookie=""):
    request = Request(
        f"http://127.0.0.1:{api_port()}/{path}", json.dumps(body).encode(),
        {"Content-Type": "application/json", "Cookie": cookie},
    )
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response), response.headers.get("Set-Cookie", "").split(";", 1)[0]
    except HTTPError as error:
        st.error(json.load(error)["error"])
    except URLError:
        st.error("실습 서버에 연결할 수 없어요. Streamlit을 다시 실행하세요.")
    return None, ""


st.set_page_config(page_title="연봉표 권한 검색")
st.title("연봉표 권한 검색")
try:
    with st.spinner("실습용 PGlite와 질문 서버를 준비하는 중"):
        api_port()
except RuntimeError as error:
    st.error(str(error))
    st.stop()

if "signed_in" not in st.session_state:
    st.caption("실습 계정 · employee / employee-demo · hr / hr-demo")
    with st.form("login"):
        user = st.text_input("계정")
        password = st.text_input("비밀번호", type="password")
        login = st.form_submit_button("로그인", type="primary")
    if login:
        profile, cookie = post("login", {"user": user, "password": password})
        if profile and cookie:
            st.session_state.signed_in = (profile["user"], cookie)
            st.rerun()
    st.stop()

user, cookie = st.session_state.signed_in
st.caption("인사팀" if user == "hr" else "일반 직원")
if st.button("로그아웃"):
    del st.session_state.signed_in
    st.rerun()

with st.form("ask"):
    question = st.text_input("질문", value="9급 1호봉의 연 기본급은 얼마예요?")
    submit = st.form_submit_button("검색", type="primary")
if submit:
    with st.spinner("권한에 맞는 문서를 확인하는 중"):
        result, _ = post("ask", {"question": question}, cookie)  # 로그인 쿠키와 질문을 같은 서버로 보냅니다.
    if result:
        st.caption("검색 후보 · " + (", ".join(result["합친 후보"]) or "없음"))
        st.subheader("답변")
        st.write(result["답변"])
        if result["출처 URL"]:
            st.link_button(result["근거"], result["출처 URL"])  # 서버가 찾은 원문으로 연결합니다.
        elif result["근거"]:
            st.caption("근거 · " + result["근거"])

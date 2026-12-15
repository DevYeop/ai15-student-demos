import streamlit as st

st.title("Streamlit 입력 연습")
st.caption("입력한 질문을 화면에 표시해요.")

# 주요 핵심 코드 🦁
# 인풋폼의 라벨과 hint
question = st.text_input("질문", placeholder="뭐라고 가상환경은 왜 만드나요?")

# 인품폼에 들어온 데이터를 출력
if question.strip():
    st.text(question)
    st.text(question)

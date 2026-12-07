import os

from anthropic import DefaultHttpxClient
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


def answer_from_doc(document, question):
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 입력해 주세요.")

    # 공식 주소로 바로 연결해 다른 주소나 프록시로 API 키가 전달되지 않게 합니다.
    with DefaultHttpxClient(trust_env=False, follow_redirects=False) as http:
        claude = ChatAnthropic(
            model="claude-haiku-4-5", api_key=key, base_url="https://api.anthropic.com",
            anthropic_proxy=None, http_client=http, max_tokens=256,
        )
        # 목요일처럼 프롬프트, 모델, 답변에서 글을 꺼내는 파서를 연결합니다.
        prompt = ChatPromptTemplate.from_messages([
            ("system", "자료만 보고 한 문장으로 답하세요. 근거가 없으면 '자료에 없어요.'라고 답하세요."),
            ("human", "자료: {document}\n질문: {question}"),
        ])
        chain = prompt | claude | StrOutputParser()
        return chain.invoke({"document": document, "question": question})

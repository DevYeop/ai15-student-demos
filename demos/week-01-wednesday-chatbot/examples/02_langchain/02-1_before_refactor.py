from os import getenv

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate

question = "가상환경은 왜 만드나요?"
load_dotenv()
if not getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 넣어 주세요.")

# 주요 핵심 코드 🦁
prompt = ChatPromptTemplate.from_template(
    '쉬운 한국어로 짧게 답하세요. 답은 "answer"에 넣고 JSON 객체 하나만 보내세요.\n'
    "질문: {question}"
)
model = ChatAnthropic(
    model="claude-haiku-4-5", base_url="https://api.anthropic.com",
    max_tokens=300, max_retries=0, timeout=30,
)

# 모델이 보낸 JSON을 파서가 Python 딕셔너리로 읽어요.
chain = prompt | model | JsonOutputParser()
result = chain.invoke({"question": question})
print(result["answer"])

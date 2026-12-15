from os import getenv

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

documents = {
    "도서관": "도서관은 평일 저녁 9시에 문을 닫습니다.",
    "식당": "학생 식당은 평일 오전 11시 30분에 점심을 시작합니다.",
    "분실물": "분실물은 1층 안내 데스크에서 찾을 수 있습니다.",
}

# RAG를 흉내내기 위한 임시 예시 코드 🦁🦁🦁
def find_context(question):
    # 이 예제에서는 질문에 있는 단어로 문장을 골라요.
    matches = []
    for word, sentence in documents.items():
        if word in question:
            matches.append(sentence)
    if not matches:
        print("찾은 근거가 없어요.")
        raise SystemExit(0)
    context = "\n".join(matches)
    print("찾은 근거")
    print(context)
    return {"context": context, "question": question}


question = "도서관은 몇 시에 문을 닫나요?"
load_dotenv()
if not getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 넣어 주세요.")

prompt = ChatPromptTemplate.from_template(
    "아래 근거만 보고 짧게 답하세요. 답을 찾을 수 없으면 근거가 부족하다고 말하세요.\n"
    "근거: {context}\n질문: {question}"
)
model = ChatAnthropic(
    model="claude-haiku-4-5", base_url="https://api.anthropic.com",
    max_tokens=300, max_retries=0, timeout=30,
)
# 모델에 질문을 보내기 전에 문장을 찾아 프롬프트에 넣어요.
chain = RunnableLambda(find_context) | prompt | model | StrOutputParser()

print(prompt)
print("--------")
print(chain.invoke(question))

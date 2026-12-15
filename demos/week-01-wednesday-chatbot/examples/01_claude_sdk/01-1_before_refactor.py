from os import getenv

from anthropic import Anthropic
from dotenv import load_dotenv

question = "가상환경은 왜 만드나요?"
load_dotenv()
if not getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 넣어 주세요.")

client = Anthropic(base_url="https://api.anthropic.com", max_retries=0, timeout=30)


# 주요 핵심 코드 🦁
# 질문을 보내고 Claude가 돌려준 첫 번째 답변 글자를 꺼내요.
response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=300,
    messages=[{"role": "user", "content": question}],
)

print(response.content[0].text)

"""Claude SDK에 모델명, 시스템 지시, 질문을 보내요."""

import os

from anthropic import Anthropic, AnthropicError


model = "claude-haiku-4-5"
pikachu = "처음 배우는 사람도 이해할 수 있게 쉬운 한국어로 짧게 답해 주세요. 끝에 숫자 100 을 붙여 주세요."
question = "가상환경은 왜 만드나요?"

api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
if not api_key:
    raise SystemExit("터미널 환경 변수에 ANTHROPIC_API_KEY를 설정하세요.")
try:
    # 주요 핵심 코드 🦁
    with Anthropic(api_key=api_key, base_url="https://api.anthropic.com", timeout=30, max_retries=0) as client:
        # 이 줄에서 고정 질문을 Claude API로 보내요.
        response = client.messages.create(
            model=model, system=pikachu, max_tokens=500,
            messages=[{"role": "user", "content": question}],
        )
except AnthropicError:
    raise SystemExit("Claude 응답을 받지 못했어요. API 키와 연결 상태를 확인하세요.") from None

reply = "\n".join(block.text for block in response.content if block.type == "text")

if not reply.strip():
    raise SystemExit("Claude 응답에 답변 글자가 없어요.")

print(question)
print(reply)

# 강사 시연 때 사용한 로컬 샘플 문구
# reply = "에러? 프로젝트마다 패키지를 따로 설치하려고 가상환경을 만들어요."

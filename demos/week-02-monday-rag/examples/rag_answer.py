import os

from anthropic import Anthropic, DefaultHttpxClient


def answer_from_doc(document, question):
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 입력해 주세요.")

    instruction = "자료만 보고 한 문장으로 답하세요. 근거가 없으면 '자료에 없어요.'라고 답하세요."
    prompt = f"자료: {document}\n질문: {question}"

    # 공식 주소로 바로 연결해 다른 주소나 프록시로 API 키가 전달되지 않게 합니다.
    with DefaultHttpxClient(trust_env=False, follow_redirects=False) as http:
        claude = Anthropic(api_key=key, base_url="https://api.anthropic.com", http_client=http)
        response = claude.messages.create(
            model="claude-haiku-4-5",
            max_tokens=256,
            system=instruction,
            messages=[{"role": "user", "content": prompt}],
        )
    return "".join(block.text for block in response.content if block.type == "text")

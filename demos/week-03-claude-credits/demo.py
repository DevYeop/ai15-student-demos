"""같은 두 질문으로 Claude 답변과 토큰 사용량을 확인합니다."""

import argparse
import os
from pathlib import Path

GUIDE = "토요일 실습에는 지급된 맥북과 충전기를 가져오세요."
MODEL = "claude-haiku-4-5-20251001"
FALLBACK = "안내문에서 확인할 수 없습니다."
CASES = [
    ("토요일에 무엇을 들고 가나요?", "맥북과 충전기를 가져오세요.", ("맥북", "충전기")),
    ("토요일에 점심이 제공되나요?", FALLBACK, (FALLBACK,)),
]


def make_client():
    from anthropic import Anthropic
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).with_name(".env"))
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit(".env에 ANTHROPIC_API_KEY를 설정하세요.")
    return Anthropic(timeout=20, max_retries=0)


def main(live):
    client = make_client() if live else None
    passed = 0
    for question, sample_answer, expected in CASES:
        answer = sample_answer
        if client is not None:
            # SDK로 질문 한 건을 보내고 응답과 토큰 사용량을 함께 받습니다.
            response = client.messages.create(
                model=MODEL,
                max_tokens=120,
                system=f"안내문 내용으로만 짧게 답하세요. 근거가 없으면 '{FALLBACK}'라고 답하세요.",
                messages=[{"role": "user", "content": f"안내문: {GUIDE}\n질문: {question}"}],
            )
            answer = "".join(block.text for block in response.content if block.type == "text")
            usage = response.usage
            print(f"입력 {usage.input_tokens}토큰 · 출력 {usage.output_tokens}토큰")

        # 이 두 문항에서는 교육생이 정한 필수 문구로 확인합니다.
        ok = all(word in answer for word in expected)
        passed += ok
        print(f"{question}\n{answer}\n{'통과' if ok else '확인 필요'}\n")

    mode = "실제 호출" if live else "오프라인 예시 답안"
    print(f"[{mode}] {passed}/{len(CASES)} 통과")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Claude API에 실제 요청 두 건을 보냅니다.")
    main(parser.parse_args().live)

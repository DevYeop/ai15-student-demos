"""가상 문서에서 질문별로 권한을 확인합니다."""

import argparse
import re

DOCUMENTS = {
    "출장비": ("출장비 안내", "숙박비는 1박 최대 10만 원입니다.", {"employee", "hr"}),
    "연봉표": ("인사팀 연봉표", "가상 A등급 기준 연봉은 5천만 원입니다.", {"hr"}),
}


def answer(question, role):
    results = []
    # 교육용 구분자입니다. 지원하는 형식은 README의 예시를 참고하세요.
    for part in re.split(r"랑|하고|그리고", question):
        part = part.strip()
        if not part:
            continue
        topic = next((name for name in DOCUMENTS if name in part), None)
        if topic is None:
            results.append(f"{part} · 답할 수 있는 자료를 찾지 못했습니다.")
            continue
        source, content, allowed_roles = DOCUMENTS[topic]
        if role not in allowed_roles:
            results.append(f"{part} · 답할 수 있는 자료를 찾지 못했습니다.")
            continue
        results.append(f"{part} · {content} [출처: {source}]")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", choices=("employee", "hr", "guest"), default="employee")
    parser.add_argument("question", nargs="?", default="출장비랑 팀별 연봉표 알려줘")
    args = parser.parse_args()
    for result in answer(args.question, args.role):
        print(result)

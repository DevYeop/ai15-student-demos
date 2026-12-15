"""Anthropic Python SDK의 기능을 하나씩 실행합니다."""

import argparse
from base64 import b64encode
from pathlib import Path

from demo import GUIDE, MODEL, make_client


def stream_answer(client):
    # 화면에 답변이 도착하는 부분부터 표시합니다.
    messages = [{"role": "user", "content": f"준비물을 쉽게 설명해줘. {GUIDE}"}]
    with client.messages.stream(model=MODEL, max_tokens=120, messages=messages) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
    print()


def extract_items(client):
    from pydantic import BaseModel

    class Supplies(BaseModel):
        items: list[str]

    messages = [{"role": "user", "content": f"준비물 목록을 뽑아줘. {GUIDE}"}]
    result = client.messages.parse(
        model=MODEL, max_tokens=160, messages=messages, output_format=Supplies,
    )
    if result.parsed_output is None:
        raise SystemExit(f"구조화된 응답을 받지 못했습니다. ({result.stop_reason})")
    print(result.parsed_output.model_dump_json())


def get_schedule():
    return "예시 일정 · 토요일 오전 10시"


def call_schedule_tool(client):
    tools = [{"name": "get_schedule", "description": "토요일 예시 수업 일정을 조회합니다.",
              "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}}]
    messages = [{"role": "user", "content": "토요일 수업은 몇 시야?"}]
    first = client.messages.create(
        model=MODEL, max_tokens=160, messages=messages, tools=tools,
        tool_choice={"type": "tool", "name": "get_schedule", "disable_parallel_tool_use": True},
    )
    tool = next((block for block in first.content if block.type == "tool_use"), None)
    if tool is None or tool.name != "get_schedule":
        raise SystemExit("일정 조회 요청을 받지 못했습니다.")

    # Claude가 요청한 함수를 Python에서 실행하고 결과를 같은 요청 ID에 연결합니다.
    messages.append({"role": "assistant", "content": first.content})
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": tool.id, "content": get_schedule()},
    ]})
    answer = client.messages.create(model=MODEL, max_tokens=160, messages=messages, tools=tools,
                                    tool_choice={"type": "none"})
    print("".join(block.text for block in answer.content if block.type == "text"))


def read_image(client, path):
    types = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
    media_type = types.get(path.suffix.lower())
    if not media_type or not path.is_file() or not 0 < path.stat().st_size <= 5_000_000:
        raise SystemExit("5MB 이하의 PNG 또는 JPEG 예제 이미지를 지정하세요.")

    source = {"type": "base64", "media_type": media_type,
              "data": b64encode(path.read_bytes()).decode("ascii")}
    content = [{"type": "image", "source": source},
               {"type": "text", "text": "수업 공지 이미지에서 준비물만 읽어줘."}]
    answer = client.messages.create(
        model=MODEL, max_tokens=160, messages=[{"role": "user", "content": content}],
    )
    print("".join(block.text for block in answer.content if block.type == "text"))


def count_input_tokens(client):
    messages = [{"role": "user", "content": GUIDE}]
    count = client.messages.count_tokens(model=MODEL, messages=messages)
    print(f"입력 약 {count.input_tokens}토큰")


if __name__ == "__main__":
    examples = {"stream": stream_answer, "json": extract_items,
                "tool": call_schedule_tool, "tokens": count_input_tokens}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", choices=[*examples, "image"])
    parser.add_argument("image_path", type=Path, nargs="?")
    options = parser.parse_args()
    if (options.feature == "image") != (options.image_path is not None):
        parser.error("image 모드에만 PNG 또는 JPEG 경로를 입력하세요.")

    with make_client() as client:
        if options.feature == "image":
            read_image(client, options.image_path)
        else:
            examples[options.feature](client)

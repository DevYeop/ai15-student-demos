"""문서와 음성이 만나는 지점은 텍스트 청크입니다."""

from io import BytesIO
from pathlib import Path
from typing import TypedDict
import hashlib

from langgraph.graph import END, START, StateGraph
import pdfplumber

AUDIO = {"wav", "mp3", "m4a", "webm"}
DOCUMENTS = {"pdf", "txt", "md"}

class Input(TypedDict, total=False):
    filename: str
    data: bytes
    audience: str
    pages: list[tuple[str, str]]
    count: int


def split_text(text, size=400):
    # PDF는 페이지를 넘어 자르지 않고, 페이지 안에서는 같은 길이로 나눕니다.
    text = " ".join(text.split())
    return [text[i:i + size] for i in range(0, len(text), size)]


def input_graph(db, embed, transcribe):
    # ⭐⭐확장자 포맷을 통해 분류하고 있다~
    def route(state):
        kind = Path(state["filename"]).suffix.lower().lstrip(".")
        if kind not in DOCUMENTS | AUDIO:
            raise ValueError("PDF, TXT, MD 또는 WAV, MP3, M4A, WEBM 파일을 올려 주세요.")
        if not state["data"] or len(state["data"]) > 24_000_000:
            raise ValueError("내용이 있는 24MB 이하 파일을 올려 주세요.")
        return "audio" if kind in AUDIO else "document"

    def document(state):
        if state["filename"].lower().endswith(".pdf"):
            with pdfplumber.open(BytesIO(state["data"])) as pdf:
                return {"pages": [(f"{i}쪽", page.extract_text() or "") for i, page in enumerate(pdf.pages, 1)]}
        return {"pages": [("", state["data"].decode("utf-8-sig"))]}

    def audio(state):
        return {"pages": [("전사본", transcribe(state["filename"], state["data"]))]}

    def store(state):
        chunks = [(page, text) for page, content in state["pages"] for text in split_text(content)]
        if not chunks or len(chunks) > 200:
            raise ValueError("추출할 텍스트가 있는 파일을 200개 이하의 청크로 나눠 올려 주세요.")
        vectors = embed([f"passage: {text}" for _, text in chunks])
        # 같은 파일을 다시 올려도 같은 권한 범위에서는 중복 저장되지 않습니다.
        fingerprint = hashlib.sha256(state["data"]).hexdigest()[:16]
        with db:
            db.executemany(
                "INSERT OR IGNORE INTO chunks VALUES (?, ?, ?, ?, ?, ?)",
                [(f"{state['audience']}:{fingerprint}:{i}", state["filename"], page,
                  state["audience"], text, vector)
                 for i, ((page, text), vector) in enumerate(zip(chunks, vectors, strict=True), 1)],
            )
        return {"count": len(chunks)}

    flow = StateGraph(Input)
    for node in (document, audio, store):
        flow.add_node(node.__name__, node)
    flow.add_conditional_edges(START, route, ["document", "audio"])
    flow.add_edge("document", "store")
    flow.add_edge("audio", "store")
    flow.add_edge("store", END)
    return flow.compile()

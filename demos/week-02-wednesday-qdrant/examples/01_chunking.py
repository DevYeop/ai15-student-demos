"""PDF 청킹을 비교하고 짧은 글에서 주제가 바뀌는 곳을 찾습니다."""

import numpy as np
import pdfplumber

from recycling import PDF, QUESTION, SIZE, infer, load_rows, query_vector

WIDTH = 160
SENTENCES = [
    "튀김하고 남은 식용유는 식혀서 빈 병에 담아요.",
    "폐식용유를 담은 병은 전용 수거함에 가져가요.",
    "와이파이에 연결하려면 비밀번호를 입력해요.",
    "와이파이 연결이 끊기면 공유기를 다시 켜요.",
]


def show_top(label, documents, question):
    def cosine(document):
        vector = document[2]
        return np.dot(vector, question) / (np.linalg.norm(vector) * np.linalg.norm(question))

    print(f"\n[{label} · {len(documents)}개]")
    for rank, (chunk_id, text, vector) in enumerate(sorted(documents, key=cosine, reverse=True)[:3], 1):
        print(f"{rank}위 {chunk_id}  {cosine((chunk_id, text, vector)):.3f}  {text}")


def main():
    rows = load_rows()
    with pdfplumber.open(PDF) as pdf:
        page = " ".join(pdf.pages[7].extract_text().split())
    # 공백을 정리한 텍스트를 160자씩 자릅니다. 조각은 겹치지 않습니다.
    fixed = [page[i:i + WIDTH] for i in range(0, len(page), WIDTH)]
    vectors = infer("e5", [f"passage: {text}" for text in fixed])
    fixed_docs = [(f"8:fixed-{i}", text, vector)
                  for i, (text, vector) in enumerate(zip(fixed, vectors, strict=True), 1)]
    row_docs = [(chunk_id, text, np.frombuffer(vector, dtype="<f4", count=SIZE))
                for chunk_id, text, pages, vector in rows if pages == "8"]
    question = query_vector()
    print(QUESTION)
    show_top(f"고정 길이 {WIDTH}자", fixed_docs, question)
    show_top("표 행", row_docs, question)

    # 주제가 한 번 바뀌는 예시입니다. 이웃한 문장끼리 얼마나 비슷한지 봅니다.
    sentences = np.array(infer("e5", [f"passage: {text}" for text in SENTENCES]))
    similarities = np.sum(sentences[:-1] * sentences[1:], axis=1)
    boundary = int(np.argmin(similarities)) + 1
    print("\n[의미 단위 · 문장 사이 유사도]", " / ".join(f"{score:.3f}" for score in similarities))
    print(f"가장 낮은 유사도 · {boundary}번 문장 뒤에서 분할")
    print("첫 청크 |", " ".join(SENTENCES[:boundary]))
    print("둘째 청크 |", " ".join(SENTENCES[boundary:]))


if __name__ == "__main__":
    main()

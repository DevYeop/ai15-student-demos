"""같은 PDF 8쪽을 두 방식으로 자르고 같은 질문으로 검색합니다."""

import numpy as np
import pdfplumber

from recycling import PDF, QUESTION, SIZE, infer, load_rows, query_vector

WIDTH = 160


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


if __name__ == "__main__":
    main()

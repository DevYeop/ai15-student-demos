"""PDF 8쪽 비고의 이웃 문장끼리 비교해 주제가 바뀌는 곳을 찾습니다."""

from math import fsum

from recycling import infer, note_paragraphs, open_pdf, show_chunk_search


def main():
    with open_pdf() as pdf:
        # 이 PDF의 비고는 번호 하나에 배출 지침 한 문장(또는 한 문장 분량)이 있습니다.
        _, sentences = note_paragraphs(pdf.pages[7].extract_text())

    # E5 벡터의 길이는 1입니다. 대응하는 값을 곱해 더하면 코사인 유사도입니다.
    vectors = infer("e5", [f"passage: {text}" for text in sentences])
    scores = [fsum(a * b for a, b in zip(left, right, strict=True))
              for left, right in zip(vectors[:-1], vectors[1:], strict=True)]
    # 이 짧은 사례에서는 가장 낮은 곳 한 번만 자릅니다.
    boundary = scores.index(min(scores)) + 1

    print("[8쪽 · 비고 원문]")
    for number, text in enumerate(sentences, 1):
        print(f"{number}. {text}")
    for number, score in enumerate(scores, 1):
        print(f"문장 {number} ↔ {number + 1} | {score:.3f}")
    print(f"문장 {boundary}번 뒤에서 분할")

    groups = sentences[:boundary], sentences[boundary:]
    chunks = [(f"8:semantic-{i}", " ".join(group), "8") for i, group in enumerate(groups, 1)]
    show_chunk_search(chunks)


if __name__ == "__main__":
    main()

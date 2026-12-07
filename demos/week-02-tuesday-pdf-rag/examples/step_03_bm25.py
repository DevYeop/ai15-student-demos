from rank_bm25 import BM25Okapi

from read_pdf import bigrams, read_chunks

QUESTION = "종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?"


def keyword_search(chunks, question):
    # 예를 들어 종이팩은 종이, 이팩으로 쪼갭니다. 질문과 청크에 같은 규칙을 씁니다.
    question_tokens = bigrams(question)
    index = BM25Okapi([bigrams(chunk["text"]) for chunk in chunks.values()])
    # BM25는 같은 토큰이 얼마나 자주 겹치는지, 다른 청크에서도 흔한지 등을 점수에 반영합니다.
    scores = index.get_scores(question_tokens)
    matches = [(chunk_id, score) for chunk_id, score in zip(chunks, scores) if score > 0]
    return sorted(matches, key=lambda match: -match[1])


if __name__ == "__main__":
    print(f"질문 · {QUESTION}")
    print("질문의 두 글자 토큰 ·", bigrams(QUESTION))
    for rank, (chunk_id, score) in enumerate(keyword_search(read_chunks(), QUESTION)[:3], start=1):
        print(f"{rank}위 · 청크 {chunk_id} · BM25 {score:.3f}")

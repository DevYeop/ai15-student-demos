"""E5 벡터와 ID만 Qdrant에 저장하고 코사인 유사도로 검색합니다."""

from recycling import COLLECTION, QUESTION, load_rows, open_collection, query_points, query_vector


def main():
    rows = load_rows()
    # 문서 벡터는 화요일 DB에서 읽고, 질문 벡터는 같은 E5 모델로 만듭니다.
    client = open_collection(rows, with_payload=False)
    hits = query_points(client, query_vector(), limit=3)
    print(QUESTION)
    print(f"Qdrant에 벡터 {client.count(COLLECTION, exact=True).count}개 저장")
    for rank, hit in enumerate(hits, 1):
        print(f"{rank}위 ID {hit.id} · 코사인 {hit.score:.3f} · payload {hit.payload}")


if __name__ == "__main__":
    main()

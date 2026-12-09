"""같은 벡터에 본문과 쪽 번호를 넣고 검색 범위를 좁힙니다."""

from qdrant_client import models

from recycling import COLLECTION, QUESTION, load_rows, open_collection, query_points, query_vector


def show_result(label, hits):
    print(f"\n[{label}]")
    for rank, hit in enumerate(hits, 1):
        payload = hit.payload
        pages = "·".join(map(str, payload["page"]))
        print(f"{rank}위 {payload['chunk_id']} · PDF {pages}쪽 · "
              f"{payload['access_level']} · 코사인 {hit.score:.3f}")
        print(payload["text"])


def main():
    rows = load_rows()
    question = query_vector()
    client = open_collection(rows)
    count = client.count(COLLECTION, exact=True).count
    print(f"{COLLECTION} 컬렉션에 포인트 {count}개 저장")
    print(QUESTION)
    hits = query_points(client, question, limit=3)
    show_result("실제 PDF · payload가 있는 벡터 검색", hits)

    # 이 메모는 수업용 가상 데이터입니다. 실제 PDF 43개는 모두 public입니다.
    fixture = ("training-note", "비공개 교육 예시용 메모", "8",
               next(vector for chunk_id, _, _, vector in rows if chunk_id == "8:8"))
    training = open_collection([*rows, fixture], restricted_id="training-note")
    on_page = models.FieldCondition(key="page", match=models.MatchValue(value=8))
    public = models.FieldCondition(key="access_level", match=models.MatchValue(value="public"))
    page_only = models.Filter(must=[on_page])
    public_only = models.Filter(must=[on_page, public])

    all_hits = query_points(training, question, limit=len(rows) + 1, filters=page_only)
    public_hits = query_points(training, question, limit=len(rows) + 1, filters=public_only)
    assert {hit.payload["chunk_id"] for hit in all_hits} - {
        hit.payload["chunk_id"] for hit in public_hits
    } == {"training-note"}
    print(f"\n가상 권한 실습 · PDF 8쪽 조건 {len(all_hits)}개 · public 조건 추가 {len(public_hits)}개")


if __name__ == "__main__":
    main()

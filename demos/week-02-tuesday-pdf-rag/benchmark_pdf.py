"""14개 고정 질문을 한 묶음으로 비교한 조사 실측 재현 코드."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from models import infer, rerank
from read_pdf import bigrams, read_chunks

QUESTIONS = [
    ("종이팩 전용수거함이 없으면 우유팩은 어떻게 배출하나요?", ["1:2"]),
    ("다 마신 우유 상자를 넣을 전용 통이 안 보여요. 어디에 버려요?", ["1:2"]),
    ("양면 코팅된 종이컵도 종이컵으로 분리배출하나요?", ["1:5"]),
    ("투명 생수병은 라벨을 떼고 뚜껑을 닫아 버리나요?", ["2:4", "6:6"]),
    ("치약 튜브 속은 물로 못 씻는데 어떻게 버려요?", ["3:2"]),
    ("건전지 없이 쓰는 플라스틱 블록은 어디로 배출하나요?", ["3:3"]),
    ("건전지로 움직이는 작은 장난감은 전지를 빼기 어렵다면 어디로 가나요?", ["5:2", "4:3"]),
    ("음식 찌꺼기가 떼어지지 않는 랩은 어디에 버려요?", ["3:4"]),
    ("택배 상자 안 하얀 스티로폼에 붙은 스티커도 떼나요?", ["4:1"]),
    ("멀쩡한 옷 말고 헌 이불도 옷 수거함에 넣어도 되나요?", ["4:2"]),
    ("깨진 LED 전구도 형광등 모으는 통에 넣나요?", ["5:3"]),
    ("튀김하고 남은 기름은 어디에 가져가요?", ["8:8"]),
    ("우리 아파트 우유팩 수거함은 몇 동 앞에 있어요?", []),
    ("우리 동네 폐가전 방문수거는 토요일 몇 시에 오나요?", []),
]
OUT = Path(__file__).with_name("benchmark_reproduced.json")
METHODS = ("keyword", "semantic", "hybrid", "rerank")


def summary(question, targets, rankings):
    return {
        "question": question, "targets": targets,
        "reference_rank": {
            method: next((rank for rank, chunk_id in enumerate(ranking, 1) if chunk_id in targets), None)
            for method, ranking in rankings.items()
        },
        "top_3": {method: ranking[:3] for method, ranking in rankings.items()},
        "hybrid_candidates": rankings["hybrid"][:8],
        "reranked_candidates": rankings["rerank"],
    }


def main():
    chunks = read_chunks()
    ids = list(chunks)
    texts = [chunk["text"] for chunk in chunks.values()]
    bm25 = BM25Okapi([bigrams(text) for text in texts])
    # 조사 실측과 같이 문서와 고정 질문을 한 번에 임베딩하고 코사인 순위를 비교한다.
    vectors = np.asarray(infer("e5", [f"passage: {text}" for text in texts]
                               + [f"query: {question}" for question, _ in QUESTIONS]))
    semantic_scores = vectors[len(ids):] @ vectors[:len(ids)].T
    pairs = []
    all_rankings = []

    for index, (question, _) in enumerate(QUESTIONS):
        lexical = dict(zip(ids, bm25.get_scores(bigrams(question))))
        semantic = dict(zip(ids, semantic_scores[index]))
        keyword_rank = sorted(ids, key=lexical.get, reverse=True)
        semantic_rank = sorted(ids, key=semantic.get, reverse=True)
        rrf = defaultdict(float)
        for method, ranking in (("keyword", keyword_rank), ("semantic", semantic_rank)):
            for rank, chunk_id in enumerate(ranking, 1):
                if method == "semantic" or lexical[chunk_id] > 0:
                    rrf[chunk_id] += 1 / (60 + rank)
        hybrid = sorted(ids, key=rrf.__getitem__, reverse=True)
        all_rankings.append({"keyword": keyword_rank, "semantic": semantic_rank, "hybrid": hybrid})
        pairs.extend((question, chunks[chunk_id]["text"]) for chunk_id in hybrid[:8])

    print(f"{len(ids)}개 청크, {len(QUESTIONS)}개 질문의 BGE 입력 {len(pairs)}쌍을 계산합니다.", flush=True)
    scores = rerank(pairs)
    rows = []
    for index, ((question, targets), rankings) in enumerate(zip(QUESTIONS, all_rankings)):
        score_by_id = dict(zip(rankings["hybrid"][:8], scores[index * 8:(index + 1) * 8]))
        rankings["rerank"] = sorted(score_by_id, key=score_by_id.get, reverse=True)
        rows.append(summary(question, targets, rankings))

    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    hits = {method: sum(row["reference_rank"][method] == 1 for row in rows if row["targets"]) for method in METHODS}
    print(f"근거 있는 12문항 Hit@1 · {hits}")
    print(OUT)


if __name__ == "__main__":
    main()

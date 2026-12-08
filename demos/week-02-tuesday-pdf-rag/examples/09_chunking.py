import sqlite3

import sqlite_vec

if not __package__:
    import _paths  # 파일을 직접 실행할 때 공통 모듈의 위치를 잡습니다.

from models import embed

sentences = [
    "튀김하고 남은 식용유는 전용수거함에 배출합니다.",
    "폐식용유에는 물이나 음식물 찌꺼기가 섞이지 않게 합니다.",
    "건전지는 폐건전지 수거함에 배출합니다.",
]
text = f"{sentences[0]} {sentences[1]}\n\n{sentences[2]}"

# 일정한 글자 수로 자르고, 앞 청크의 마지막 5글자를 다음에 겹칩니다.
size, overlap = 34, 5
fixed = []
for start in range(0, len(text), size - overlap):
    fixed.append(text[start:start + size])
    if start + size >= len(text):
        break

# 문단은 빈 줄에서 나눕니다.
paragraphs = text.split("\n\n")

vectors = embed([f"passage: {sentence}" for sentence in sentences])
semantic = [sentences[0]]
with sqlite3.connect(":memory:") as db:
    db.enable_load_extension(True)
    sqlite_vec.load(db)
    db.enable_load_extension(False)
    for index, sentence in enumerate(sentences[1:], start=1):
        # 바로 앞 문장과 뜻이 멀어지면 새 청크를 시작합니다.
        distance = db.execute(
            "SELECT vec_distance_cosine(?, ?)", (vectors[index - 1], vectors[index])
        ).fetchone()[0]
        if distance > 0.095:  # 이 예문에서만 쓰는 코사인 거리 기준입니다.
            semantic.append(sentence)
        else:
            semantic[-1] += " " + sentence

for label, chunks in [("고정 길이", fixed), ("문단", paragraphs), ("의미 단위", semantic)]:
    print(f"[{label} · {len(chunks)}개]")
    for chunk in chunks:
        print(repr(chunk))

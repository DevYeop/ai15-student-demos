"""두 관리자가 읽은 설정으로 덮어쓰기와 충돌 검사를 비교합니다."""

import sqlite3
from contextlib import closing


def save(db, message, version, check_version):
    if check_version:
        update = db.execute(
            "UPDATE settings SET message = ?, version = version + 1 "
            "WHERE id = 1 AND version = ?", (message, version),
        )
    else:
        update = db.execute(
            "UPDATE settings SET message = ?, version = version + 1 WHERE id = 1",
            (message,),
        )
    db.commit()
    return update.rowcount == 1


def compare(check_version):
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(
            "CREATE TABLE settings (id INTEGER PRIMARY KEY, message TEXT, version INTEGER);"
            "INSERT INTO settings VALUES (1, '안녕하세요', 1);"
        )
        version_a, = db.execute("SELECT version FROM settings WHERE id = 1").fetchone()
        version_b, = db.execute("SELECT version FROM settings WHERE id = 1").fetchone()
        save(db, "A가 쓴 인사말", version_a, check_version)
        saved = save(db, "B가 쓴 인사말", version_b, check_version)
        print("버전 검사 적용" if check_version else "버전 검사 전")
        print("B 저장 성공" if saved else "B 저장 충돌 · 새로고침 후 다시 확인")
        print("최종 설정:", db.execute("SELECT message, version FROM settings").fetchone())
        return saved


if __name__ == "__main__":
    compare(check_version=False)
    compare(check_version=True)

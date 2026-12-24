"""0-Token SQLite FTS5 Chinese bigram search demo with --self-test.

Why bigrams? SQLite's default unicode61 tokenizer doesn't segment Chinese words.
Splitting contiguous CJK runs into overlapping 2-char tokens gives fast, zero-dep
substring search with standard library sqlite3 alone.

Usage:
    python fts_search_demo.py --self-test
"""

from __future__ import annotations

import re
import sqlite3
import sys

CJK_RUN = re.compile(r"[\u4e00-\u9fff]+")
ASCII_WORD = re.compile(r"[A-Za-z0-9_]+")


def tokenize(text: str) -> str:
    tokens: list[str] = []
    for match in ASCII_WORD.finditer(text.lower()):
        tokens.append(match.group(0))
    for match in CJK_RUN.finditer(text):
        run = match.group(0)
        if len(run) == 1:
            tokens.append(run)
        else:
            tokens.extend(run[i : i + 2] for i in range(len(run) - 1))
    return " ".join(tokens)


def build_index(docs: list[tuple[str, str]]) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE VIRTUAL TABLE notes USING fts5(title, body, search_tokens)")
    conn.executemany(
        "INSERT INTO notes(title, body, search_tokens) VALUES (?, ?, ?)",
        [(title, body, tokenize(f"{title} {body}")) for title, body in docs],
    )
    return conn


def search(conn: sqlite3.Connection, query: str) -> list[tuple[str, str]]:
    groups: list[str] = []
    for part in query.split():
        part_tokens = tokenize(part).split()
        if part_tokens:
            groups.append("(" + " AND ".join(f'"{tok}"' for tok in part_tokens) + ")")
    if not groups:
        return []
    match_expr = " AND ".join(groups)
    rows = conn.execute(
        "SELECT title, body FROM notes WHERE notes MATCH ? ORDER BY rank",
        (match_expr,),
    ).fetchall()
    return [(r[0], r[1]) for r in rows]


def run_self_test() -> int:
    docs = [
        ("静默定时脚本", "用 pythonw.exe 跑纯 Python 脚本，并把异常写入同目录日志文件。"),
        ("外部状态文件", "关掉会话复用，只用控长 80 行的 memory.md 更新上次执行进度。"),
        ("离线自测门禁", "用 tempfile.TemporaryDirectory() 验证去重与页面生成逻辑。"),
    ]
    conn = build_index(docs)
    try:
        hits1 = search(conn, "静默 脚本")
        assert len(hits1) == 1 and hits1[0][0] == "静默定时脚本", f"unexpected hits1: {hits1}"

        hits2 = search(conn, "会话复用")
        assert len(hits2) == 1 and hits2[0][0] == "外部状态文件", f"unexpected hits2: {hits2}"

        hits3 = search(conn, "tempfile")
        assert len(hits3) == 1 and hits3[0][0] == "离线自测门禁", f"unexpected hits3: {hits3}"

        hits4 = search(conn, "不存在的关键词")
        assert hits4 == [], f"expected empty, got {hits4}"
    finally:
        conn.close()

    print("SELF_TEST_OK: fts_search_demo.py passed (4/4 Chinese & ASCII queries verified).")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return run_self_test()
    print("Run with --self-test to verify SQLite FTS5 Chinese bigram search.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

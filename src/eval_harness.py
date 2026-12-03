import re
import sqlite3
import time
from collections import Counter
from pathlib import Path


def results_match(gold_rows, predicted_rows, order_matters):
    """Compare two query results.

    Row order is enforced only when order_matters is True. Otherwise rows are
    compared as multisets, so duplicate rows still count.
    A failed query (None) never matches anything.
    """
    if gold_rows is None or predicted_rows is None:
        return False
    if order_matters:
        return gold_rows == predicted_rows
    return Counter(gold_rows) == Counter(predicted_rows)


def top_level_only(sql):
    """Return the SQL with everything inside parentheses removed."""
    depth = 0
    kept = []
    for ch in sql:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif depth == 0:
            kept.append(ch)
    return "".join(kept)


def has_order_by(sql):
    """True if the query has an ORDER BY at the top level (not in a subquery or window)."""
    pattern = r"\border\s+by\b"
    return re.search(pattern, top_level_only(sql), flags=re.IGNORECASE) is not None


def is_safe_select(sql):
    """True if the SQL is a single SELECT statement."""
    stripped = sql.strip().rstrip(";")
    return stripped.lower().startswith("select") and ";" not in stripped


def run_query(db_path, sql, time_limit=5):
    """Run a query read-only with a real time limit. Returns rows, or None on failure."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    deadline = time.time() + time_limit

    def check_time():
        # SQLite aborts the query when this returns non-zero.
        return time.time() > deadline

    conn.set_progress_handler(check_time, 10000)
    try:
        return conn.execute(sql).fetchall()
    except sqlite3.Error:
        return None
    finally:
        conn.close()


if __name__ == "__main__":
    print("Running tests...")

    # results_match
    assert results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=False) is True
    assert results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=True) is False
    assert results_match([("Ram", 20), ("Sita", 22)], [("Ram", 20), ("Ram", 20), ("Sita", 22)], order_matters=False) is False
    assert results_match([], None, order_matters=False) is False  # failed query must not match an empty result

    # has_order_by
    assert has_order_by("select name from students order by age") is True
    assert has_order_by("SELECT name FROM students ORDER  BY age") is True
    assert has_order_by("SELECT name FROM (SELECT * FROM students ORDER BY age) WHERE age > 18") is False
    assert has_order_by("SELECT name FROM students") is False
    assert has_order_by("SELECT name, RANK() OVER (ORDER BY age) FROM students") is False
    assert has_order_by("SELECT name FROM students ORDER BY age") is True

    # is_safe_select
    assert is_safe_select("SELECT name FROM students;") is True
    assert is_safe_select("select name from students") is True
    assert is_safe_select("DROP TABLE students") is False
    assert is_safe_select("SELECT 1; DROP TABLE students") is False

    # run_query (needs data/test.db, created by scripts/make_test_db.py)
    db = Path("data/test.db")
    if db.exists():
        rows = run_query(str(db), "SELECT name FROM students WHERE age > 18")
        assert rows is not None and len(rows) > 0

        assert run_query(str(db), "DROP TABLE students") is None  # read-only blocks writes

        start = time.time()
        result = run_query(
            str(db),
            "WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM r) SELECT count(*) FROM r",
            time_limit=2,
        )
        elapsed = time.time() - start
        assert result is None
        assert 1.5 < elapsed < 5, f"timeout misbehaved: took {elapsed:.2f}s"
        print(f"Infinite query stopped after {elapsed:.2f}s")
    else:
        print("Skipping run_query tests: run `python scripts/make_test_db.py` first.")

    print("All tests passed!")
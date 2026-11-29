from collections import Counter

def results_match(gold_rows, predicted_rows, order_matters):
    if order_matters:
        return gold_rows == predicted_rows
    else:
        return Counter(gold_rows) == Counter(predicted_rows)

print("Testing results_match function:")
# A
print(results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=False))
# B
print(results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=True))
# C
print(results_match([("Ram", 20), ("Sita", 22)], [("Ram", 20), ("Ram", 20), ("Sita", 22)], order_matters=False))

def top_level_only(sql):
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

import re

def has_order_by(sql):
    pattern = r"(?i)\border\s+by\b"
    top_level_sql = top_level_only(sql)
    return re.search(pattern, top_level_sql) is not None

print("Testing has_order_by function:")
print(has_order_by("select name from students order by age"))                                   # want True
print(has_order_by("SELECT name FROM students ORDER  BY age"))                                  # want True
print(has_order_by("SELECT name FROM (SELECT * FROM students ORDER BY age) WHERE age > 18"))    # want False
print(has_order_by("SELECT name FROM students"))    
print(has_order_by("SELECT name, RANK() OVER (ORDER BY age) FROM students"))   # want False
print(has_order_by("SELECT name FROM students ORDER BY age"))                    # want True

# want False

def is_safe_select(sql):
    stripped = sql.strip().rstrip(";")
    return stripped.upper().startswith("SELECT") and ";" not in stripped

print("Testing is_safe_select function:")
print(is_safe_select("SELECT name FROM students;"))             # want True
print(is_safe_select("select name from students"))              # want True
print(is_safe_select("DROP TABLE students"))                    # want False
print(is_safe_select("SELECT 1; DROP TABLE students"))          # want False
                          
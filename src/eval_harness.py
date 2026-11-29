from collections import Counter

def results_match(gold_rows, predicted_rows, order_matters):
    if order_matters:
        return gold_rows == predicted_rows
    else:
        return Counter(gold_rows) == Counter(predicted_rows)

# A
print(results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=False))
# B
print(results_match([("Ram", 20), ("Sita", 22)], [("Sita", 22), ("Ram", 20)], order_matters=True))
# C
print(results_match([("Ram", 20), ("Sita", 22)], [("Ram", 20), ("Ram", 20), ("Sita", 22)], order_matters=False))
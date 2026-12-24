from src.intelligence.embedding_engine import find_best_semantic_match


test_columns = [

    "Compensation",

    "Municipality",

    "DOB",

    "Remuneration",

    "Headquarters",

    "Branch",

    "Invoice Number",

    "Customer",

    "Product",

    "Review",

]


for column in test_columns:

    result = find_best_semantic_match(column)

    print()

    print(column)

    print(result)

print()

print("Supported Semantic Types")

print("-" * 35)

for semantic_type in find_best_semantic_match.__globals__["CONCEPT_EMBEDDINGS"]:

    print(semantic_type)

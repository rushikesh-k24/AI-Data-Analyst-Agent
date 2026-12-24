from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

from .semantic_concepts import SEMANTIC_CONCEPTS

# Local embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

# ---------------------------------------------------------
# Pre-compute embeddings for all semantic concepts
# This runs only once when the module is imported.
# ---------------------------------------------------------

CONCEPT_EMBEDDINGS = {}

for semantic_type, concepts in SEMANTIC_CONCEPTS.items():

    CONCEPT_EMBEDDINGS[semantic_type] = []

    for concept in concepts:

        embedding = model.encode(
            concept,
            convert_to_tensor=True,
        )

        CONCEPT_EMBEDDINGS[semantic_type].append(
            (concept, embedding)
        )


def get_available_semantic_types() -> list[str]:
    """
    Return all supported semantic types.
    """

    return list(CONCEPT_EMBEDDINGS.keys())


def find_best_semantic_match(
    column_name: str,
    column_profile: dict | None = None,
) -> dict:

    """
    Find the closest semantic type using embeddings.
    """

    if not column_name or not str(column_name).strip():

        return {
            "semantic_type": "UNKNOWN",
            "confidence": 0.0,
            "matched_concept": "",
        }

    column_name = str(column_name).strip()

    column_embedding = model.encode(
        column_name,
        convert_to_tensor=True,
    )

    best_type = "UNKNOWN"
    best_score = 0.0
    best_match = ""

    for semantic_type, concept_data in CONCEPT_EMBEDDINGS.items():

        for concept, concept_embedding in concept_data:

            similarity = cos_sim(
                column_embedding,
                concept_embedding,
            ).item()

            if similarity > best_score:

                best_score = similarity
                best_type = semantic_type
                best_match = concept

    return {
        "semantic_type": best_type,
        "confidence": round(best_score * 100, 2),
        "matched_concept": best_match,
    }

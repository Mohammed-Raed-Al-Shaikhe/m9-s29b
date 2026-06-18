"""Hybrid GraphRAG retrieval:

  1. Embed the natural-language query (sentence-transformers).
  2. Use Neo4j's native vector index to retrieve top-k vector-similar recipes.
  3. For each candidate recipe, traverse one Cypher hop to gather context
    (cuisine name, author, ingredient list).
  4. Fuse vector similarity + structural signal into a single ranked score.

Returns: list of {recipe_id, name, score, context} ordered by score DESC.
"""

from __future__ import annotations
from sentence_transformers import SentenceTransformer
from .vector_search import vector_candidates
from .traversal import expand_context
from .fuse import fuse


def hybrid_retrieve(
    driver,
    embedder: SentenceTransformer,
    query: str,
    k: int = 10,
) -> list[dict]:
    """
    Run the full hybrid pipeline for a single natural-language query.
    """

    # Step 1: Retrieve top-k vector candidates
    vector_results = vector_candidates(
        driver,
        embedder,
        query,
        k,
    )

    # Step 2: Gather graph context for each candidate
    contexts = {}

    for recipe in vector_results:
        recipe_id = recipe["recipe_id"]

        contexts[recipe_id] = expand_context(
            driver,
            recipe_id,
        )

    # Step 3: Fuse vector scores and graph context
    fused_results = fuse(
        vector_results,
        contexts,
    )

    # Step 4: Return top-k ranked results
    return fused_results[:k]
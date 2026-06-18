# Learner Notes — Stretch Thu (GraphRAG Hybrid Retrieval)

## Design decisions

### Vector candidates

- I used Neo4j's native vector index through the procedure:

```cypher
CALL db.index.vector.queryNodes('recipe_descriptions', $k, $vector)
```

- I did not tune the vector index configuration because the assignment fixture already provided the index with 384 dimensions and cosine similarity.
- I used the same value of `k` for both candidate retrieval and final ranking. Given the small dataset (50 recipes), increasing candidate-k would likely have limited impact on recall.

### Traversal

- I fetched context lazily, one query per candidate recipe.
- This approach is simple to implement and easy to understand.
- Since the fixture contains only 50 recipes and retrieval is limited to at most 10 candidates, the performance cost is negligible.
- In a production environment, I would batch the traversal queries to reduce database round trips and improve scalability.

### Fusion

- I implemented the documented fusion rule exactly as specified, adding a structural boost for the presence of cuisine, author, and ingredient information.

- This rule may under-perform when structural completeness does not necessarily indicate relevance. A recipe with complete metadata may outrank a more semantically relevant recipe that has fewer graph relationships.

- One alternative fusion rule would weight ingredient overlap:

```text
final_score =
    vector_score +
    0.2 * normalized_ingredient_overlap
```

- Another alternative would leverage the cuisine hierarchy through `[:SUBCLASS_OF*0..]` and reward recipes whose cuisine matches the query directly or through an ancestor cuisine.

- This alternative would likely improve retrieval for queries involving cuisine categories such as Sichuan, Chinese, Italian, or Japanese dishes.

## Eval observations

- The pipeline performed best on queries containing strong semantic signals such as cuisine names, cooking styles, or distinctive ingredients.

- Queries with clear cuisine associations generally retrieved the expected recipes within the top results.

- The weaker cases were highly descriptive queries that relied on subtle sensory language or broad paraphrasing.

- In those cases, some retrieved recipes were semantically similar but belonged to a different cuisine or recipe category.

- This suggests that MiniLM-L6-v2 captures general semantic similarity effectively but may struggle with fine-grained distinctions in a specialized recipe domain.

- Larger embedding models or domain-specific fine-tuning would likely improve retrieval quality for nuanced food descriptions.

## Production framing

- The GraphRAG hybrid approach combines semantic retrieval with structured graph knowledge.

- A vector-only retrieval system can find recipes with similar descriptions, but it cannot naturally incorporate cuisine, author, and ingredient relationships into the ranking process.

- The Neo4j-side fusion allowed context-rich recipes to be promoted over context-poor recipes with similar vector scores.

- This demonstrates how graph traversal can provide additional evidence beyond semantic similarity alone, producing rankings that a pure vector-search pipeline could not generate.
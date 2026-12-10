WITH allowed AS MATERIALIZED (
    SELECT c.id, c.body, d.title, c.terms, c.embedding
    FROM ai15_thu.chunks c JOIN ai15_thu.documents d ON d.id = c.document_id
    WHERE d.id IN ('guide', 'salary')
      -- 권한을 먼저 적용하고 허용된 청크에만 순위를 매깁니다.
      AND (d.audience = 'public' OR (d.audience = 'hr' AND %(role)s = 'hr'))
), keyword_hits AS (
    SELECT id, cardinality(ARRAY(
        SELECT unnest(terms) INTERSECT SELECT unnest(%(terms)s::text[])
    )) AS hits
    FROM allowed WHERE terms && %(terms)s::text[]
), keyword AS (
    SELECT id, row_number() OVER (ORDER BY hits DESC, id) AS rank
    FROM keyword_hits ORDER BY rank LIMIT 5
), semantic AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> %(query)s::vector, id) AS rank
    FROM allowed ORDER BY rank LIMIT 5
), candidates AS (
    SELECT id FROM keyword
    UNION
    SELECT id FROM semantic
)
-- RRF는 키워드와 벡터 검색에서 받은 순위를 합칩니다.
SELECT a.id, a.body, a.title, k.rank AS keyword_rank, s.rank AS vector_rank,
       COALESCE(1.0 / (60 + k.rank), 0)
       + COALESCE(1.0 / (60 + s.rank), 0) AS rrf
FROM candidates c JOIN allowed a USING (id)
LEFT JOIN keyword k USING (id)
LEFT JOIN semantic s USING (id)
ORDER BY rrf DESC, a.id;

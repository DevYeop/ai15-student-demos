SELECT count(*) AS 공개_청크
FROM ai15_thu.chunks AS c
JOIN ai15_thu.documents AS d ON d.id = c.document_id
WHERE d.id = 'pdf' AND d.audience = 'public';

BEGIN;
UPDATE ai15_thu.documents
SET audience = 'hr'
WHERE id = 'pdf';

SELECT count(*) AS 공개_청크
FROM ai15_thu.chunks AS c
JOIN ai15_thu.documents AS d ON d.id = c.document_id
WHERE d.id = 'pdf' AND d.audience = 'public';
ROLLBACK;

SELECT count(*) AS 공개_청크
FROM ai15_thu.chunks AS c
JOIN ai15_thu.documents AS d ON d.id = c.document_id
WHERE d.id = 'pdf' AND d.audience = 'public';

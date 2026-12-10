-- 2026년 일반직 9급 1~3호봉 월봉급(원). 공개 원문을 실습에서 인사팀 전용으로 가정합니다.
-- https://www.mpm.go.kr/mpm/info/resultPay/bizSalary/2026/
BEGIN;
CREATE TEMP TABLE salary_documents (id text PRIMARY KEY, audience text NOT NULL);
CREATE TEMP TABLE salary_chunks (
    document_id text REFERENCES salary_documents(id),
    body text NOT NULL,
    monthly_base integer
);
INSERT INTO salary_documents VALUES ('guide', 'public'), ('salary', 'hr');
INSERT INTO salary_chunks VALUES
    ('guide', '보수 안내와 관련한 문의는 인사팀에 접수합니다.', NULL),
    ('salary', '9급 1호봉', 2133000),
    ('salary', '9급 2호봉', 2147600),
    ('salary', '9급 3호봉', 2168000);

-- 실서비스에서는 서버가 로그인 세션에서 role을 가져옵니다.
CREATE TEMP VIEW visible_salary_chunks AS
SELECT u.role, c.body, c.monthly_base * 12 AS annual_base_won
FROM (VALUES ('employee'), ('hr')) AS u(role)
CROSS JOIN salary_chunks AS c
JOIN salary_documents AS d ON d.id = c.document_id
WHERE d.audience = 'public' OR u.role = 'hr';

SELECT * FROM visible_salary_chunks ORDER BY role, body;

UPDATE salary_documents
SET audience = 'public'
WHERE id = 'salary'; -- 이 문서를 가리키는 연봉 청크 3개가 새 권한을 읽습니다.

SELECT * FROM visible_salary_chunks ORDER BY role, body;
ROLLBACK;

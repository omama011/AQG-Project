-- Apply once to databases created before the Assessment.status fields existed.
ALTER TABLE assessments
    ADD COLUMN status ENUM('PENDING', 'COMPLETED', 'FAILED') NOT NULL DEFAULT 'PENDING',
    ADD COLUMN error_message TEXT NULL;

-- Existing assessments already have their generation result persisted.
UPDATE assessments
SET status = 'COMPLETED'
WHERE EXISTS (
    SELECT 1
    FROM questions
    WHERE questions.assessment_id = assessments.assessment_id
);

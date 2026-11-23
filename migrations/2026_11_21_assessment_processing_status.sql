-- Apply once to databases whose assessments.status enum lacks PROCESSING.
ALTER TABLE assessments
    MODIFY COLUMN status ENUM('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')
        NOT NULL DEFAULT 'PENDING';

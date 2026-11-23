-- Apply once to databases created before document processing status was added.
ALTER TABLE doc_files
    ADD COLUMN processing_status ENUM('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')
        NOT NULL DEFAULT 'PENDING',
    ADD COLUMN processing_error TEXT NULL;

-- Existing rows have no durable job state. Preserve completed rows and mark
-- other legacy rows failed so the UI does not display them as pending forever.
UPDATE doc_files
SET processing_status = 'COMPLETED', processing_error = NULL
WHERE file_id > 0 AND is_processed = 1;

UPDATE doc_files
SET processing_status = 'FAILED',
    processing_error = 'Processing state unavailable for this existing upload. Please upload the document again.'
WHERE file_id > 0 AND is_processed = 0;

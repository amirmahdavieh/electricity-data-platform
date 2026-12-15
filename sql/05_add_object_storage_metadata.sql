ALTER TABLE metadata.ingestion_runs
    ADD COLUMN IF NOT EXISTS storage_bucket TEXT,
    ADD COLUMN IF NOT EXISTS object_name TEXT,
    ADD COLUMN IF NOT EXISTS object_version_id TEXT,
    ADD COLUMN IF NOT EXISTS checksum_sha256 VARCHAR(64);
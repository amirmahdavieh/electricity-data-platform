ALTER TABLE metadata.ingestion_runs
ADD COLUMN IF NOT EXISTS loaded_row_count INTEGER
CHECK (loaded_row_count >= 0);
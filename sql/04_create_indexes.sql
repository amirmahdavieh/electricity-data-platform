CREATE INDEX IF NOT EXISTS idx_generation_ingestion_id
    ON raw.electricity_generation(ingestion_id);

CREATE INDEX IF NOT EXISTS idx_prices_ingestion_id
    ON raw.day_ahead_prices(ingestion_id);
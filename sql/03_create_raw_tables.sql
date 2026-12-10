CREATE TABLE IF NOT EXISTS raw.electricity_generation (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    start_time TIMESTAMPTZ NOT NULL UNIQUE,
    end_time TIMESTAMPTZ NOT NULL,

    biomass_mwh NUMERIC,
    hydropower_mwh NUMERIC,
    wind_offshore_mwh NUMERIC,
    wind_onshore_mwh NUMERIC,
    photovoltaics_mwh NUMERIC,
    other_renewable_mwh NUMERIC,
    nuclear_mwh NUMERIC,
    lignite_mwh NUMERIC,
    hard_coal_mwh NUMERIC,
    fossil_gas_mwh NUMERIC,
    hydro_pumped_storage_mwh NUMERIC,
    other_conventional_mwh NUMERIC,

    ingestion_id BIGINT NOT NULL
        REFERENCES metadata.ingestion_runs(id),

    CHECK (end_time > start_time)
);


CREATE TABLE IF NOT EXISTS raw.day_ahead_prices (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    start_time TIMESTAMPTZ NOT NULL UNIQUE,
    end_time TIMESTAMPTZ NOT NULL,

    germany_luxembourg_eur_mwh NUMERIC,
    de_lu_neighbours_avg_eur_mwh NUMERIC,
    belgium_eur_mwh NUMERIC,
    denmark_1_eur_mwh NUMERIC,
    denmark_2_eur_mwh NUMERIC,
    france_eur_mwh NUMERIC,
    netherlands_eur_mwh NUMERIC,
    norway_2_eur_mwh NUMERIC,
    austria_eur_mwh NUMERIC,
    poland_eur_mwh NUMERIC,
    sweden_4_eur_mwh NUMERIC,
    switzerland_eur_mwh NUMERIC,
    czech_republic_eur_mwh NUMERIC,
    de_at_lu_eur_mwh NUMERIC,
    northern_italy_eur_mwh NUMERIC,
    slovenia_eur_mwh NUMERIC,
    hungary_eur_mwh NUMERIC,

    ingestion_id BIGINT NOT NULL
        REFERENCES metadata.ingestion_runs(id),

    CHECK (end_time > start_time)
);
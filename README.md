# Electricity Data Platform

## Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip freeze > requirements.txt
```

## Docker

```powershell
docker compose up -d
docker compose down
docker compose ps
docker compose logs postgres
docker volume ls
docker volume inspect electricity-data-platform_postgres_data
```

## PostgreSQL Connection

```powershell
docker compose exec postgres psql -U electricity_platform_user -d electricity_db
```

## Database Initialization

```powershell
Get-Content sql/01_create_schemas.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_db

Get-Content sql/02_create_metadata_tables.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_db

Get-Content sql/03_create_raw_tables.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_db

Get-Content sql/04_create_indexes.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_db
```

## PostgreSQL Commands

```sql
\l
\dn
\dt raw.*
\dt metadata.*
\d raw.electricity_generation
\d raw.day_ahead_prices
\d metadata.ingestion_runs
\di raw.*
\q
```

## Database Verification

```sql
SELECT current_database(), current_user;

SELECT * FROM raw.electricity_generation;
SELECT * FROM raw.day_ahead_prices;
SELECT * FROM metadata.ingestion_runs;

SELECT COUNT(*) FROM raw.electricity_generation;
SELECT COUNT(*) FROM raw.day_ahead_prices;
SELECT COUNT(*) FROM metadata.ingestion_runs;
```

## Database Connection Test

```powershell
python -m ingestion.database
```

## CSV Ingestion Pipeline

```powershell
python -m ingestion.pipeline
```

## Test Database Creation

```powershell
docker compose exec postgres psql -U electricity_platform_user -d electricity_db
```

```sql
CREATE DATABASE electricity_test_db;
\q
```

## Test Database Initialization

```powershell
Get-Content sql/01_create_schemas.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_test_db

Get-Content sql/02_create_metadata_tables.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_test_db

Get-Content sql/03_create_raw_tables.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_test_db

Get-Content sql/04_create_indexes.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U electricity_platform_user -d electricity_test_db
```

## Test Database Connection

```powershell
docker compose exec postgres psql -U electricity_platform_user -d electricity_test_db
```

## Unit Testing

```powershell
python -m pytest tests/test_csv_reader.py -v
python -m pytest tests/test_parser.py -v
python -m pytest tests/test_validator.py -v
```

## Integration Testing

```powershell
python -m pytest tests/test_loader.py -v
```

## All Tests

```powershell
python -m pytest -v
```

## Pytest Commands

```powershell
python -m pytest -q
python -m pytest -x
python -m pytest --lf
python -m pytest -k parser
```

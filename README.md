# Tomorrow.io Weather Scraper Assignment

## Overview

This assignment involves building a small system that scrapes the Tomorrow.io API for forecasts and recent weather history for a set of 10 predefined geographic locations. The data is stored in a PostgreSQL database, and the system allows querying and visualization via Jupyter notebooks.

## Features

* Scrapes hourly weather forecasts and recent history from Tomorrow.io.
* Stores data in PostgreSQL with proper schema and constraints.
* Handles backfilling and merges in case of duplicate entries.
* Provides Jupyter notebooks for data exploration and visualization.

## Technology Choices

* **Python**: Primary language for API calls, data processing, and database operations.
* **SQLAlchemy**: ORM for interacting with PostgreSQL.
* **PostgreSQL**: SQL database for structured storage and querying.
* **Docker & Docker Compose**: Containerization for reproducibility and easy deployment.
* **APScheduler**: For scheduling hourly scraping jobs.
* **Jupyter Notebook**: For visualizing data and querying results.

## Repository Structure

* `Dockerfile` — Builds the scraper container.
* `docker-compose.yml` — Orchestrates PostgreSQL, scraper, and Jupyter notebook services.
* `requirements.txt` — Python dependencies.
* `scripts/init-db.sql` — Initializes the database schema and populates the 10 locations.
* `tomorrow/` — Python code for scraper and database operations.
* `analyze.ipynb` — Jupyter notebook for querying and visualizing data.
* `.env` — Optional environment variables file for storing the API token securely.

## Running the System

### 1. Set the API token

Create a `.env` file in the repository root:

```env
TOMORROW_API_KEY=your_api_key_here
```

### 2. Start the services

```bash
make run-docker
```

### 3. Access Jupyter Notebook

Open your browser and navigate to [http://localhost:8888](http://localhost:8888). The token for login will be printed in the container logs.

### 4. Stop and cleanup

```bash
make stop-docker
```

## Database Connection in Jupyter Notebook

```python
import pandas as pd
from sqlalchemy import create_engine
import os

PGHOST = os.getenv('PGHOST', 'localhost')
PGPORT = os.getenv('PGPORT', '5432')
PGDB = os.getenv('PGDATABASE', 'tomorrow')
PGUSER = os.getenv('PGUSER', 'postgres')
PGPW = os.getenv('PGPASSWORD', 'postgres')

engine = create_engine(f'postgresql://{PGUSER}:{PGPW}@{PGHOST}:{PGPORT}/{PGDB}')
```

## SQL Queries

### Latest Temperature and Wind Speed per Geolocation

```sql
SELECT l.id, l.label, l.lat, l.lon, w.temperature_c, w.wind_speed_m_s, w.ts
FROM locations l
LEFT JOIN LATERAL (
  SELECT * FROM weather_points wp
  WHERE wp.location_id = l.id
  ORDER BY wp.retrieved_at DESC, wp.ts DESC
  LIMIT 1
) w ON true;
```

### Hourly Time Series for a Selected Location (last 24h to 5 days ahead)

```sql
SELECT ts, temperature_c, wind_speed_m_s, is_forecast
FROM weather_points
WHERE location_id = 1
  AND ts >= now() - interval '24 hours'
  AND ts <= now() + interval '5 days'
ORDER BY ts;
```

## Design Notes

* **Backfilling**: The scraper supports merging data with `ON CONFLICT DO UPDATE` on `(location_id, ts, is_forecast)`.
* **Error Handling**: The scraper handles duplicate key errors gracefully.
* **Data Storage**: Each weather data point includes `ts` (timestamp), `retrieved_at`, `is_forecast`, `temperature_c`, `wind_speed_m_s`, `humidity_percent`, `precip_mm`, and `raw_json`.
* **Scheduler**: Runs hourly to fetch new forecasts and updates the database.

## Running the Assignment

1. Clone the repository.
2. Add `.env` with `TOMORROW_API_KEY`.
3. Build and start services using `docker compose up --build` or `make run-docker`
4. Access Jupyter Notebook at [http://localhost:8888](http://localhost:8888) to query and visualize data.
5. Clean up with `docker compose down --volumes` or make `stop-docker`.

## References

* [Tomorrow.io API Documentation](https://docs.tomorrow.io/reference/welcome)
* [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
* [PostgreSQL Documentation](https://www.postgresql.org/docs/)
* [APScheduler Documentation](https://apscheduler.readthedocs.io/en/stable/)

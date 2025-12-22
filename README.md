# Weather Station Airflow Setup

Apache Airflow setup for collecting weather station data using Docker Compose.

## Overview

This project uses Apache Airflow to fetch weather data from the Weather.com PWS (Personal Weather Station) API and store it in a PostgreSQL database. The setup runs entirely in Docker containers using the CeleryExecutor.

## Architecture

- **Airflow Version:** 2.7.0
- **Executor:** CeleryExecutor
- **Database:** PostgreSQL 13
- **Message Broker:** Redis
- **Components:**
  - Webserver (UI at http://localhost:8080)
  - Scheduler
  - Celery Worker
  - Triggerer
  - PostgreSQL database
  - Redis broker

## Prerequisites

- Docker
- Docker Compose (or `docker compose` plugin)
- Weather.com API key ([get one here](https://www.wunderground.com/pws/overview))

## Setup Instructions

### 1. Clone the Repository

```bash
git clone git@github.com:Andrew-InTheBox/weather-station.git
cd weather-station
```

### 2. Configure Environment Variables

Copy the example environment file and add your API key:

```bash
cp .env.example .env
```

Edit `.env` and replace `your_api_key_here` with your actual Weather.com API key:

```bash
WEATHER_API_KEY=your_actual_api_key_here
```

### 3. Start Airflow

```bash
docker compose up -d
```

This will:
- Pull the required Docker images
- Initialize the Airflow database
- Create the default admin user (username: `airflow`, password: `airflow`)
- Start all Airflow services

### 4. Access the Web UI

Open your browser to http://localhost:8080

- **Username:** airflow
- **Password:** airflow

### 5. Configure Database Connection

Before running the weather DAG, you need to configure the `postgres_warehouse` connection in Airflow:

1. Go to Admin > Connections in the Airflow UI
2. Add a new connection with ID `postgres_warehouse`
3. Configure it to point to your target PostgreSQL warehouse

## Project Structure

```
.
├── dags/                   # Airflow DAG definitions
│   └── weather_api.py      # Weather data collection DAG
├── logs/                   # Airflow execution logs (not in git)
├── plugins/                # Custom Airflow plugins
├── config/                 # Additional configuration files
├── docker-compose.yaml     # Docker Compose configuration
├── airflow.sh              # Helper script for running Airflow CLI commands
├── .env                    # Environment variables (configure before use)
└── .env.example            # Example environment file
```

## Weather DAG

The `weather_data_dag` collects data from two weather stations every 5 minutes:
- KMOKANSA763
- KMOALDRI5

To add more stations, edit `dags/weather_api.py` and add station IDs to the `station_ids` list.

## Useful Commands

### Run Airflow CLI commands

Use the provided helper script:

```bash
./airflow.sh <command>
```

Example:
```bash
./airflow.sh dags list
```

### Check service status

```bash
docker compose ps
```

### View logs

```bash
docker compose logs -f airflow-scheduler
docker compose logs -f airflow-worker
```

### Stop all services

```bash
docker compose down
```

### Stop and remove all data

```bash
docker compose down -v
```

## Security Notes

- This is a **development setup** - do not use in production without hardening
- Default credentials are used (airflow/airflow)
- The Fernet key is empty - connections are not encrypted
- API key is loaded from environment variables (never commit the actual key)

## Troubleshooting

### Permission Issues

If you encounter permission errors with logs or DAG files, ensure `AIRFLOW_UID` in `.env` matches your user ID:

```bash
echo "AIRFLOW_UID=$(id -u)" > .env
```

### DAG not appearing

- Check that the DAG file is in the `dags/` directory
- Wait up to 30 seconds for the scheduler to pick up changes
- Check scheduler logs: `docker compose logs airflow-scheduler`

## License

Apache License 2.0 (following Apache Airflow's license)

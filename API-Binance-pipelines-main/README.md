# Binance Pipeline

This project is an automated data pipeline that extracts, processes, and loads cryptocurrency market data from the Binance API. It leverages Apache Airflow for orchestration and is containerized using Docker for easy deployment and scalability.

## Architecture & Workflow

The pipeline is designed with a modular ETL (Extract, Transform, Load) architecture:

1. **Extract (`src/ingestion/binance_api.py`)**:
   - Connects to the Binance API to fetch historical trades data for specified symbols (e.g., BTCUSDT, ETHUSDT).
   - Manages state by keeping track of the latest fetched timestamp to enable incremental data loads.
   - Saves the raw fetched data locally as temporary CSV files.

2. **Transform (`src/processing/process.py`)**:
   - Reads the raw CSV data.
   - Performs data cleaning operations such as casting data types and renaming columns based on predefined configurations.
   - Converts Unix timestamps into human-readable datetime formats.
   - Outputs the processed data into temporary CSV files for the next stage.

3. **Load (Azure Blob / ADLS)**:
   - Reads the transformed data.
   - Converts the dataset into an optimized columnar format (Parquet) using `pyarrow`.
   - Stores the Parquet files into Azure Blob Storage / Azure Data Lake Storage (ADLS) partitioned by date.

## Orchestration

Apache Airflow orchestrates the pipeline execution.
- DAGs (e.g., `airflow/dags/btcusdt_dag.py`) are scheduled to run hourly.
- They execute the Extract, Transform, and Load scripts sequentially via the `BashOperator`.

## Infrastructure

The entire infrastructure is defined in `docker-compose.yaml`, utilizing the `CeleryExecutor` for Airflow to support distributed task execution. The stack includes:
- **Airflow Webserver & Scheduler**: For DAG management and scheduling.
- **Airflow Worker**: For executing pipeline tasks.
- **PostgreSQL**: Serving as the Airflow metadata database.
- **Redis**: Acting as the message broker for Celery.

## Prerequisites & Setup

To run this project locally, ensure you have Docker and Docker Compose installed.

1. Clone the repository.
2. Ensure you have your environment variables set up (in `.env`) for Azure storage.
3. Start the infrastructure:
```bash
   docker-compose up -d
```
4. Access the Airflow UI at `http://localhost:8081` (default credentials: airflow/airflow) and enable your DAGs.

---

## CI/CD Pipeline

This project uses GitHub Actions to automatically deploy changes to your server on every push to the `main` branch.

### If this repository is not yours

Use your own GitHub account and deploy from your fork:

1. Fork this repository to your GitHub account.
2. Clone your fork on the server machine.
3. Set the server repo remote to your fork URL.
4. Push code changes to your fork `main` branch.
5. GitHub Actions in your fork will deploy to your server.

Example server setup:
```bash
git clone https://github.com/<your-username>/<your-fork>.git /home/<user>/airflow
cd /home/<user>/airflow
git checkout main
```

### How deployment works

```
Push to main (your fork)
      ↓
GitHub Actions detects what changed
      ↓
SSH into server → git pull
      ↓
DAG/plugin change only?  →  No restart needed (volume-mounted, auto-picked up)
Config/code change?      →  Rolling restart: scheduler → worker → webserver
      ↓
Health check: polls /health until Airflow is back up
```

### Zero-downtime strategy

Services are restarted one by one using `docker compose up -d --no-deps`, ensuring the webserver stays available as long as possible. The database (PostgreSQL) and message broker (Redis) are never restarted during deployments.

### Deployment workflow

The workflow is defined in `.github/workflows/deploy.yaml`.

Configure these GitHub Actions secrets in your forked repository:

- `EC2_HOST`: Public IP or DNS of the server.
- `EC2_USER`: SSH username (for example `ec2-user`).
- `EC2_SSH_KEY`: Private SSH key content (`.pem` content).
- `EC2_PROJECT_PATH`: Absolute project path on server (for example `/home/ec2-user/airflow`).

### Trigger conditions

- Direct push to `main`: deploys.
- Pull request merged into `main`: deploys.
- Pull request opened (not merged): does not deploy.
# Customer Data Pipeline

A data pipeline with 3 Docker services: Flask → FastAPI → PostgreSQL.

## Prerequisites
- Docker Desktop (running)
- Python 3.10+
- Git

## How to Run

```bash
# 1. Start all services
docker-compose up -d

# 2. Wait ~15 seconds for services to be ready, then test Flask
curl http://localhost:5000/api/customers?page=1&limit=5

# 3. Ingest data from Flask into PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# 4. Query customers from PostgreSQL via FastAPI
curl http://localhost:8000/api/customers?page=1&limit=5

# 5. Get single customer
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure
```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## API Endpoints

### Flask Mock Server (port 5000)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/health | Health check |
| GET | /api/customers?page=1&limit=10 | Paginated customers |
| GET | /api/customers/{id} | Single customer |

### FastAPI Pipeline (port 8000)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/health | Health check |
| POST | /api/ingest | Fetch from Flask → upsert to PostgreSQL |
| GET | /api/customers?page=1&limit=10 | Paginated from DB |
| GET | /api/customers/{id} | Single customer from DB |

## Stop Services
```bash
docker-compose down
```

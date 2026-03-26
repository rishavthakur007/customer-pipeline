import requests
from datetime import datetime, date
from sqlalchemy.orm import Session
from models.customer import Customer

FLASK_BASE_URL = "http://mock-server:5000"   # service name from docker-compose


def fetch_all_customers_from_flask() -> list:
    """
    Like a RestTemplate call in Spring Boot.
    Handles pagination automatically — keeps fetching until all pages done.
    """
    all_customers = []
    page = 1
    limit = 10

    while True:
        response = requests.get(
            f"{FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit}
        )
        response.raise_for_status()   # throws if HTTP error (like RestTemplate)
        body = response.json()

        data = body.get("data", [])
        all_customers.extend(data)    # like addAll() in Java

        # Stop when we've collected all records
        if len(all_customers) >= body.get("total", 0):
            break

        page += 1

    return all_customers


def parse_date(value: str):
    """Safely parse date string — returns None if empty/null"""
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def parse_datetime(value: str):
    """Safely parse datetime string — returns None if empty/null"""
    if not value:
        return None
    return datetime.fromisoformat(value)


def ingest_customers(db: Session) -> int:
    """
    Like a @Transactional @Service method in Spring Boot.
    Fetches from Flask and upserts into PostgreSQL.
    Upsert = insert if not exists, update if exists (like JPA merge())
    """
    customers_data = fetch_all_customers_from_flask()

    for record in customers_data:
        # Build the Customer entity — like new Customer() + setters
        customer = Customer(
            customer_id     = record["customer_id"],
            first_name      = record["first_name"],
            last_name       = record["last_name"],
            email           = record["email"],
            phone           = record.get("phone"),
            address         = record.get("address"),
            date_of_birth   = parse_date(record.get("date_of_birth")),
            account_balance = record.get("account_balance"),
            created_at      = parse_datetime(record.get("created_at")),
        )

        # merge() = upsert: INSERT if new, UPDATE if primary key exists
        # Like entityManager.merge() in Spring Boot
        db.merge(customer)

    db.commit()   # like @Transactional committing at method end
    return len(customers_data)

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models.customer import Customer
from services.ingestion import ingest_customers

# Creates all tables if they don't exist — like spring.jpa.hibernate.ddl-auto=update
Base.metadata.create_all(bind=engine)

# Like @SpringBootApplication — creates the FastAPI app
app = FastAPI(title="Customer Pipeline Service")


# ---------- ENDPOINT 1: POST /api/ingest ----------
# Fetches from Flask and loads into PostgreSQL
@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    # Depends(get_db) = @Autowired db session for this request
    try:
        count = ingest_customers(db)
        return {"status": "success", "records_processed": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- ENDPOINT 2: GET /api/customers (paginated) ----------
@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    # Like Pageable in Spring Data JPA
    offset = (page - 1) * limit
    total = db.query(Customer).count()
    customers = db.query(Customer).offset(offset).limit(limit).all()

    # Convert SQLAlchemy objects to dicts — like DTOs in Spring
    data = [
        {
            "customer_id":     c.customer_id,
            "first_name":      c.first_name,
            "last_name":       c.last_name,
            "email":           c.email,
            "phone":           c.phone,
            "address":         c.address,
            "date_of_birth":   str(c.date_of_birth) if c.date_of_birth else None,
            "account_balance": float(c.account_balance) if c.account_balance else None,
            "created_at":      str(c.created_at) if c.created_at else None,
        }
        for c in customers   # Python list comprehension — like .stream().map() in Java
    ]

    return {"data": data, "total": total, "page": page, "limit": limit}


# ---------- ENDPOINT 3: GET /api/customers/{id} ----------
@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    # Like repository.findById(id).orElseThrow()
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {
        "customer_id":     customer.customer_id,
        "first_name":      customer.first_name,
        "last_name":       customer.last_name,
        "email":           customer.email,
        "phone":           customer.phone,
        "address":         customer.address,
        "date_of_birth":   str(customer.date_of_birth) if customer.date_of_birth else None,
        "account_balance": float(customer.account_balance) if customer.account_balance else None,
        "created_at":      str(customer.created_at) if customer.created_at else None,
    }


# ---------- Health check ----------
@app.get("/api/health")
def health():
    return {"status": "ok"}

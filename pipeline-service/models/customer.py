from sqlalchemy import Column, String, Text, Date, DECIMAL, TIMESTAMP
from database import Base

# Like @Entity @Table(name="customers") in Spring Boot
class Customer(Base):
    __tablename__ = "customers"

    # Like @Id @Column in Spring Boot
    customer_id     = Column(String(50),  primary_key=True)
    first_name      = Column(String(100), nullable=False)
    last_name       = Column(String(100), nullable=False)
    email           = Column(String(255), nullable=False)
    phone           = Column(String(20))
    address         = Column(Text)
    date_of_birth   = Column(Date)
    account_balance = Column(DECIMAL(15, 2))
    created_at      = Column(TIMESTAMP)

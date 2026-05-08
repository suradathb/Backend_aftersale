import typer
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from app.core.config import settings
from app.db.session import Base, engine, SessionLocal
from app.core.security import get_password_hash
from app.models.domain import *
from app.models.enums import UserRole
from app.api.auth import router as auth_router
from app.api.routes import router as api_router

cli = typer.Typer()

app = FastAPI(title=settings.APP_NAME)

origins = [x.strip() for x in settings.CORS_ORIGINS.split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(api_router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}

@cli.command("init-db")
def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database initialized")

@cli.command("seed")
def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        branch = db.execute(select(Branch).where(Branch.code == "BKK-01")).scalar_one_or_none()
        if not branch:
            branch = Branch(code="BKK-01", name="Bangkok Main Service", phone="020000000", address="Bangkok")
            db.add(branch)
            db.flush()

        admin = db.execute(select(User).where(User.email == "admin@example.com")).scalar_one_or_none()
        if not admin:
            admin = User(
                email="admin@example.com",
                full_name="System Admin",
                hashed_password=get_password_hash("admin1234"),
                role=UserRole.ADMIN,
                branch_id=branch.id,
            )
            db.add(admin)

        sa = db.execute(select(User).where(User.email == "sa@example.com")).scalar_one_or_none()
        if not sa:
            sa = User(
                email="sa@example.com",
                full_name="Service Advisor",
                hashed_password=get_password_hash("sa1234"),
                role=UserRole.SERVICE_ADVISOR,
                branch_id=branch.id,
            )
            db.add(sa)

        tech = db.execute(select(User).where(User.email == "tech@example.com")).scalar_one_or_none()
        if not tech:
            tech = User(
                email="tech@example.com",
                full_name="Technician One",
                hashed_password=get_password_hash("tech1234"),
                role=UserRole.TECHNICIAN,
                branch_id=branch.id,
            )
            db.add(tech)

        customer = db.execute(select(Customer).where(Customer.phone == "0811111111")).scalar_one_or_none()
        if not customer:
            customer = Customer(name="Demo Customer", phone="0811111111", email="customer@example.com")
            db.add(customer)
            db.flush()

        vehicle = db.execute(select(Vehicle).where(Vehicle.vin == "VIN-DEMO-0001")).scalar_one_or_none()
        if not vehicle:
            vehicle = Vehicle(vin="VIN-DEMO-0001", plate_number="กก-1234", plate_province="กรุงเทพมหานคร", brand="DemoCar", model="Model X", model_year=2024, color="White", customer_id=customer.id)
            db.add(vehicle)

        if not db.execute(select(LaborCode).where(LaborCode.code == "LAB001")).scalar_one_or_none():
            db.add(LaborCode(code="LAB001", name="เปลี่ยนน้ำมันเครื่อง", standard_hours=0.5, standard_price=500, category="MA"))
            db.add(LaborCode(code="LAB002", name="ตรวจระบบเบรก", standard_hours=1.0, standard_price=900, category="BRAKE"))

        if not db.execute(select(Part).where(Part.part_no == "OIL-001")).scalar_one_or_none():
            db.add(Part(part_no="OIL-001", name="Engine Oil 5W-30", unit_cost=700, unit_price=1200, min_stock=10))
            db.add(Part(part_no="FILTER-001", name="Oil Filter", unit_cost=150, unit_price=350, min_stock=10))

        db.commit()
        print("Seed completed")
    finally:
        db.close()

if __name__ == "__main__":
    cli()

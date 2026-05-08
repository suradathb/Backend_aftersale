# Vehicle Aftersales Backend

Backend สำหรับระบบ Aftersales ศูนย์บริการรถยนต์แบบครบวงจร

## Stack
- FastAPI
- SQLAlchemy 2.x
- Pydantic v2
- JWT Auth
- SQLite default
- เปลี่ยน DB ได้ด้วย `DATABASE_URL`

## Quick Start

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
python -m app.main init-db
python -m app.main seed
uvicorn app.main:app --reload
```

เปิด Swagger:

```text
http://127.0.0.1:8000/docs
```

Default user:

```text
email: admin@example.com
password: admin1234
```

## SQL Server ตัวอย่าง

แก้ `.env`

```env
DATABASE_URL=mssql+pyodbc://sa:YourPassword@localhost:1433/AftersalesDB?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
```

จากนั้นรัน:

```bash
python -m app.main init-db
python -m app.main seed
```

## Main Modules

- Auth / User / Role
- Customer
- Vehicle
- Appointment
- Service Job / Job Card
- Inspection
- Quotation
- Work Order / Technician Task
- Parts / Inventory / Stock Movement
- Warranty Claim
- Insurance Claim
- Invoice / Payment
- QC Checklist
- Delivery
- Follow-up / CRM
- Dashboard


email: admin@example.com
password: admin1234
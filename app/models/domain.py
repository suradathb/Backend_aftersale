from datetime import datetime, date
from sqlalchemy import String, Text, DateTime, Date, ForeignKey, Numeric, Integer, Boolean, Enum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base
from app.models.base import TimestampMixin
from app.models.enums import *

class Branch(Base, TimestampMixin):
    __tablename__ = "branches"
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class User(Base, TimestampMixin):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.SERVICE_ADVISOR)
    branch_id: Mapped[int | None] = mapped_column(ForeignKey("branches.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    branch = relationship("Branch")

class Customer(Base, TimestampMixin):
    __tablename__ = "customers"
    customer_code: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    customer_type: Mapped[str] = mapped_column(String(50), default="PERSON")
    name: Mapped[str] = mapped_column(String(255), index=True)
    phone: Mapped[str | None] = mapped_column(String(50), index=True, nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    line_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tax_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    customer_level: Mapped[str] = mapped_column(String(50), default="NORMAL")
    vehicles = relationship("Vehicle", back_populates="customer")

class Vehicle(Base, TimestampMixin):
    __tablename__ = "vehicles"
    vin: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    plate_number: Mapped[str | None] = mapped_column(String(50), index=True, nullable=True)
    plate_province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    brand: Mapped[str] = mapped_column(String(100))
    model: Mapped[str] = mapped_column(String(100))
    model_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    color: Mapped[str | None] = mapped_column(String(100), nullable=True)
    current_mileage: Mapped[int] = mapped_column(Integer, default=0)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    warranty_expire_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    customer = relationship("Customer", back_populates="vehicles")

class Appointment(Base, TimestampMixin):
    __tablename__ = "appointments"
    appointment_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"))
    advisor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime)
    service_type: Mapped[str] = mapped_column(String(100))
    symptom_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[AppointmentStatus] = mapped_column(Enum(AppointmentStatus), default=AppointmentStatus.CREATED)
    customer = relationship("Customer")
    vehicle = relationship("Vehicle")
    branch = relationship("Branch")
    advisor = relationship("User")

class ServiceJob(Base, TimestampMixin):
    __tablename__ = "service_jobs"
    job_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    appointment_id: Mapped[int | None] = mapped_column(ForeignKey("appointments.id"), nullable=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"))
    service_advisor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.CHECKED_IN)
    mileage: Mapped[int] = mapped_column(Integer, default=0)
    fuel_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    customer_complaint: Mapped[str | None] = mapped_column(Text, nullable=True)
    vehicle_condition_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_delivery_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_delivery_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    total_amount: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    payment_status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), default=PaymentStatus.UNPAID)
    customer = relationship("Customer")
    vehicle = relationship("Vehicle")
    branch = relationship("Branch")
    service_advisor = relationship("User")

class Inspection(Base, TimestampMixin):
    __tablename__ = "inspections"
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    inspector_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    diagnostic_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    finding: Mapped[str] = mapped_column(Text)
    urgency: Mapped[str] = mapped_column(String(50), default="NORMAL")
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    service_job = relationship("ServiceJob")
    inspector = relationship("User")

class LaborCode(Base, TimestampMixin):
    __tablename__ = "labor_codes"
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    standard_hours: Mapped[float] = mapped_column(Numeric(8,2), default=0)
    standard_price: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class Part(Base, TimestampMixin):
    __tablename__ = "parts"
    part_no: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)
    compatible_model: Mapped[str | None] = mapped_column(String(255), nullable=True)
    unit_cost: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    unit_price: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    min_stock: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class PartInventory(Base, TimestampMixin):
    __tablename__ = "part_inventory"
    __table_args__ = (UniqueConstraint("part_id", "branch_id", "location", name="uq_part_branch_location"),)
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"))
    location: Mapped[str] = mapped_column(String(100), default="MAIN")
    quantity_on_hand: Mapped[int] = mapped_column(Integer, default=0)
    quantity_reserved: Mapped[int] = mapped_column(Integer, default=0)
    part = relationship("Part")
    branch = relationship("Branch")

class PartTransaction(Base, TimestampMixin):
    __tablename__ = "part_transactions"
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"))
    service_job_id: Mapped[int | None] = mapped_column(ForeignKey("service_jobs.id"), nullable=True)
    transaction_type: Mapped[str] = mapped_column(String(50)) # IN, OUT, RESERVE, RETURN, ADJUST
    quantity: Mapped[int] = mapped_column(Integer)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

class Quotation(Base, TimestampMixin):
    __tablename__ = "quotations"
    quotation_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    status: Mapped[QuotationStatus] = mapped_column(Enum(QuotationStatus), default=QuotationStatus.DRAFT)
    subtotal: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    discount: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    vat: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    total: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    customer_approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    service_job = relationship("ServiceJob")
    items = relationship("QuotationItem", cascade="all, delete-orphan")

class QuotationItem(Base, TimestampMixin):
    __tablename__ = "quotation_items"
    quotation_id: Mapped[int] = mapped_column(ForeignKey("quotations.id"))
    item_type: Mapped[str] = mapped_column(String(50)) # LABOR, PART, MATERIAL, OTHER
    description: Mapped[str] = mapped_column(String(255))
    labor_code_id: Mapped[int | None] = mapped_column(ForeignKey("labor_codes.id"), nullable=True)
    part_id: Mapped[int | None] = mapped_column(ForeignKey("parts.id"), nullable=True)
    quantity: Mapped[float] = mapped_column(Numeric(10,2), default=1)
    unit_price: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    line_total: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    is_customer_approved: Mapped[bool] = mapped_column(Boolean, default=False)

class WorkOrder(Base, TimestampMixin):
    __tablename__ = "work_orders"
    work_order_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    technician_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    bay_no: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[WorkOrderStatus] = mapped_column(Enum(WorkOrderStatus), default=WorkOrderStatus.WAITING)
    planned_start_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    planned_end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_start_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    service_job = relationship("ServiceJob")
    technician = relationship("User")
    tasks = relationship("WorkOrderTask", cascade="all, delete-orphan")

class WorkOrderTask(Base, TimestampMixin):
    __tablename__ = "work_order_tasks"
    work_order_id: Mapped[int] = mapped_column(ForeignKey("work_orders.id"))
    labor_code_id: Mapped[int | None] = mapped_column(ForeignKey("labor_codes.id"), nullable=True)
    description: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(50), default="WAITING")
    actual_hours: Mapped[float] = mapped_column(Numeric(8,2), default=0)

class WarrantyClaim(Base, TimestampMixin):
    __tablename__ = "warranty_claims"
    claim_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    claim_type: Mapped[str] = mapped_column(String(100), default="WARRANTY")
    status: Mapped[ClaimStatus] = mapped_column(Enum(ClaimStatus), default=ClaimStatus.DRAFT)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    claim_amount: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    approved_amount: Mapped[float] = mapped_column(Numeric(12,2), default=0)

class InsuranceClaim(Base, TimestampMixin):
    __tablename__ = "insurance_claims"
    claim_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    insurance_company: Mapped[str] = mapped_column(String(255))
    policy_no: Mapped[str | None] = mapped_column(String(100), nullable=True)
    surveyor_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[ClaimStatus] = mapped_column(Enum(ClaimStatus), default=ClaimStatus.DRAFT)
    approved_amount: Mapped[float] = mapped_column(Numeric(12,2), default=0)

class Invoice(Base, TimestampMixin):
    __tablename__ = "invoices"
    invoice_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    subtotal: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    discount: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    vat: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    total: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), default=PaymentStatus.UNPAID)
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    items = relationship("InvoiceItem", cascade="all, delete-orphan")

class InvoiceItem(Base, TimestampMixin):
    __tablename__ = "invoice_items"
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id"))
    description: Mapped[str] = mapped_column(String(255))
    quantity: Mapped[float] = mapped_column(Numeric(10,2), default=1)
    unit_price: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    line_total: Mapped[float] = mapped_column(Numeric(12,2), default=0)

class Payment(Base, TimestampMixin):
    __tablename__ = "payments"
    payment_no: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id"))
    method: Mapped[str] = mapped_column(String(50))
    amount: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    paid_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    reference_no: Mapped[str | None] = mapped_column(String(100), nullable=True)

class QCChecklist(Base, TimestampMixin):
    __tablename__ = "qc_checklists"
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    checked_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[QCStatus] = mapped_column(Enum(QCStatus), default=QCStatus.PASS)
    checklist_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

class DeliveryRecord(Base, TimestampMixin):
    __tablename__ = "delivery_records"
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"), unique=True)
    delivered_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    delivered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    customer_signature: Mapped[str | None] = mapped_column(Text, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

class FollowUp(Base, TimestampMixin):
    __tablename__ = "followups"
    service_job_id: Mapped[int] = mapped_column(ForeignKey("service_jobs.id"))
    followup_type: Mapped[str] = mapped_column(String(50), default="CALL")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    result: Mapped[str | None] = mapped_column(Text, nullable=True)
    satisfaction_score: Mapped[int | None] = mapped_column(Integer, nullable=True)

class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(100))
    entity_name: Mapped[str] = mapped_column(String(100))
    entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)

from datetime import datetime, date
from pydantic import BaseModel, EmailStr
from app.schemas.common import ORMBase
from app.models.enums import *

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class BranchCreate(BaseModel):
    code: str
    name: str
    phone: str | None = None
    address: str | None = None

class BranchOut(ORMBase, BranchCreate):
    id: int
    is_active: bool

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: UserRole = UserRole.SERVICE_ADVISOR
    branch_id: int | None = None

class UserOut(ORMBase):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    branch_id: int | None
    is_active: bool

class CustomerCreate(BaseModel):
    customer_code: str | None = None
    customer_type: str = "PERSON"
    name: str
    phone: str | None = None
    email: str | None = None
    line_id: str | None = None
    tax_id: str | None = None
    address: str | None = None
    customer_level: str = "NORMAL"

class CustomerOut(ORMBase, CustomerCreate):
    id: int

class VehicleCreate(BaseModel):
    vin: str
    plate_number: str | None = None
    plate_province: str | None = None
    brand: str
    model: str
    model_year: int | None = None
    color: str | None = None
    current_mileage: int = 0
    purchase_date: date | None = None
    warranty_expire_date: date | None = None
    customer_id: int

class VehicleOut(ORMBase, VehicleCreate):
    id: int

class AppointmentCreate(BaseModel):
    appointment_no: str
    customer_id: int
    vehicle_id: int
    branch_id: int
    advisor_id: int | None = None
    scheduled_at: datetime
    service_type: str
    symptom_note: str | None = None

class AppointmentOut(ORMBase, AppointmentCreate):
    id: int
    status: AppointmentStatus

class ServiceJobCreate(BaseModel):
    job_no: str
    appointment_id: int | None = None
    customer_id: int
    vehicle_id: int
    branch_id: int
    service_advisor_id: int | None = None
    mileage: int = 0
    fuel_level: str | None = None
    customer_complaint: str | None = None
    vehicle_condition_note: str | None = None
    estimated_delivery_at: datetime | None = None

class ServiceJobUpdateStatus(BaseModel):
    status: JobStatus

class ServiceJobOut(ORMBase, ServiceJobCreate):
    id: int
    status: JobStatus
    total_amount: float
    payment_status: PaymentStatus

class InspectionCreate(BaseModel):
    service_job_id: int
    inspector_id: int | None = None
    diagnostic_code: str | None = None
    finding: str
    urgency: str = "NORMAL"
    recommendation: str | None = None

class InspectionOut(ORMBase, InspectionCreate):
    id: int

class LaborCodeCreate(BaseModel):
    code: str
    name: str
    standard_hours: float = 0
    standard_price: float = 0
    category: str | None = None

class LaborCodeOut(ORMBase, LaborCodeCreate):
    id: int
    is_active: bool

class PartCreate(BaseModel):
    part_no: str
    name: str
    brand: str | None = None
    compatible_model: str | None = None
    unit_cost: float = 0
    unit_price: float = 0
    min_stock: int = 0

class PartOut(ORMBase, PartCreate):
    id: int
    is_active: bool

class InventoryCreate(BaseModel):
    part_id: int
    branch_id: int
    location: str = "MAIN"
    quantity_on_hand: int = 0
    quantity_reserved: int = 0

class InventoryOut(ORMBase, InventoryCreate):
    id: int

class QuotationItemIn(BaseModel):
    item_type: str
    description: str
    labor_code_id: int | None = None
    part_id: int | None = None
    quantity: float = 1
    unit_price: float = 0

class QuotationCreate(BaseModel):
    quotation_no: str
    service_job_id: int
    discount: float = 0
    vat_rate: float = 0.07
    items: list[QuotationItemIn] = []

class QuotationOut(ORMBase):
    id: int
    quotation_no: str
    service_job_id: int
    status: QuotationStatus
    subtotal: float
    discount: float
    vat: float
    total: float

class WorkOrderTaskIn(BaseModel):
    labor_code_id: int | None = None
    description: str

class WorkOrderCreate(BaseModel):
    work_order_no: str
    service_job_id: int
    technician_id: int | None = None
    bay_no: str | None = None
    planned_start_at: datetime | None = None
    planned_end_at: datetime | None = None
    note: str | None = None
    tasks: list[WorkOrderTaskIn] = []

class WorkOrderOut(ORMBase):
    id: int
    work_order_no: str
    service_job_id: int
    technician_id: int | None
    bay_no: str | None
    status: WorkOrderStatus

class ClaimCreate(BaseModel):
    claim_no: str
    service_job_id: int
    description: str | None = None
    claim_amount: float = 0

class WarrantyClaimOut(ORMBase):
    id: int
    claim_no: str
    service_job_id: int
    claim_type: str
    status: ClaimStatus
    claim_amount: float
    approved_amount: float

class InsuranceClaimCreate(BaseModel):
    claim_no: str
    service_job_id: int
    insurance_company: str
    policy_no: str | None = None
    surveyor_name: str | None = None
    approved_amount: float = 0

class InsuranceClaimOut(ORMBase, InsuranceClaimCreate):
    id: int
    status: ClaimStatus

class InvoiceItemIn(BaseModel):
    description: str
    quantity: float = 1
    unit_price: float = 0

class InvoiceCreate(BaseModel):
    invoice_no: str
    service_job_id: int
    customer_id: int
    discount: float = 0
    vat_rate: float = 0.07
    items: list[InvoiceItemIn] = []

class InvoiceOut(ORMBase):
    id: int
    invoice_no: str
    service_job_id: int
    customer_id: int
    subtotal: float
    discount: float
    vat: float
    total: float
    status: PaymentStatus

class PaymentCreate(BaseModel):
    payment_no: str
    invoice_id: int
    method: str
    amount: float
    reference_no: str | None = None

class PaymentOut(ORMBase, PaymentCreate):
    id: int

class QCChecklistCreate(BaseModel):
    service_job_id: int
    checked_by_id: int | None = None
    status: QCStatus = QCStatus.PASS
    checklist_json: str | None = None
    note: str | None = None

class QCChecklistOut(ORMBase, QCChecklistCreate):
    id: int

class DeliveryCreate(BaseModel):
    service_job_id: int
    delivered_by_id: int | None = None
    customer_signature: str | None = None
    note: str | None = None

class DeliveryOut(ORMBase, DeliveryCreate):
    id: int
    delivered_at: datetime

class FollowUpCreate(BaseModel):
    service_job_id: int
    followup_type: str = "CALL"
    scheduled_at: datetime | None = None
    result: str | None = None
    satisfaction_score: int | None = None

class FollowUpOut(ORMBase, FollowUpCreate):
    id: int

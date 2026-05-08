from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.domain import *
from app.models.enums import JobStatus, PaymentStatus, QuotationStatus, WorkOrderStatus
from app.schemas.domain import *
from app.services.crud import CRUDService
from app.core.security import get_password_hash

router = APIRouter(tags=["Aftersales"])

def not_found():
    raise HTTPException(status_code=404, detail="Not found")

def add_crud_routes(prefix: str, tag: str, model, create_schema, out_schema):
    service = CRUDService(model)
    r = APIRouter(prefix=prefix, tags=[tag], dependencies=[Depends(get_current_user)])

    @r.get("", response_model=list[out_schema])
    def list_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
        return service.list(db, skip, limit)

    @r.get("/{item_id}", response_model=out_schema)
    def get_item(item_id: int, db: Session = Depends(get_db)):
        obj = service.get(db, item_id)
        if not obj:
            not_found()
        return obj

    @r.post("", response_model=out_schema)
    def create_item(payload: create_schema, db: Session = Depends(get_db)):
        return service.create(db, payload.model_dump())

    @r.put("/{item_id}", response_model=out_schema)
    def update_item(item_id: int, payload: create_schema, db: Session = Depends(get_db)):
        obj = service.update(db, item_id, payload.model_dump())
        if not obj:
            not_found()
        return obj

    @r.delete("/{item_id}")
    def delete_item(item_id: int, db: Session = Depends(get_db)):
        ok = service.delete(db, item_id)
        if not ok:
            not_found()
        return {"message": "deleted"}

    return r

router.include_router(add_crud_routes("/branches", "Branches", Branch, BranchCreate, BranchOut))
router.include_router(add_crud_routes("/customers", "Customers", Customer, CustomerCreate, CustomerOut))
router.include_router(add_crud_routes("/vehicles", "Vehicles", Vehicle, VehicleCreate, VehicleOut))
router.include_router(add_crud_routes("/appointments", "Appointments", Appointment, AppointmentCreate, AppointmentOut))
router.include_router(add_crud_routes("/inspections", "Inspections", Inspection, InspectionCreate, InspectionOut))
router.include_router(add_crud_routes("/labor-codes", "Labor Codes", LaborCode, LaborCodeCreate, LaborCodeOut))
router.include_router(add_crud_routes("/parts", "Parts", Part, PartCreate, PartOut))
router.include_router(add_crud_routes("/inventory", "Inventory", PartInventory, InventoryCreate, InventoryOut))
router.include_router(add_crud_routes("/insurance-claims", "Insurance Claims", InsuranceClaim, InsuranceClaimCreate, InsuranceClaimOut))
router.include_router(add_crud_routes("/qc", "QC", QCChecklist, QCChecklistCreate, QCChecklistOut))
router.include_router(add_crud_routes("/deliveries", "Deliveries", DeliveryRecord, DeliveryCreate, DeliveryOut))
router.include_router(add_crud_routes("/followups", "Followups", FollowUp, FollowUpCreate, FollowUpOut))

@router.post("/users", response_model=UserOut, dependencies=[Depends(get_current_user)])
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        role=payload.role,
        branch_id=payload.branch_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.get("/users", response_model=list[UserOut], dependencies=[Depends(get_current_user)])
def list_users(db: Session = Depends(get_db)):
    return db.execute(select(User)).scalars().all()

@router.post("/service-jobs", response_model=ServiceJobOut, dependencies=[Depends(get_current_user)])
def create_service_job(payload: ServiceJobCreate, db: Session = Depends(get_db)):
    job = ServiceJob(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@router.get("/service-jobs", response_model=list[ServiceJobOut], dependencies=[Depends(get_current_user)])
def list_service_jobs(status: JobStatus | None = None, db: Session = Depends(get_db)):
    stmt = select(ServiceJob)
    if status:
        stmt = stmt.where(ServiceJob.status == status)
    return db.execute(stmt.order_by(ServiceJob.id.desc())).scalars().all()

@router.get("/service-jobs/{job_id}", response_model=ServiceJobOut, dependencies=[Depends(get_current_user)])
def get_service_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(ServiceJob, job_id)
    if not job:
        not_found()
    return job

@router.patch("/service-jobs/{job_id}/status", response_model=ServiceJobOut, dependencies=[Depends(get_current_user)])
def update_job_status(job_id: int, payload: ServiceJobUpdateStatus, db: Session = Depends(get_db)):
    job = db.get(ServiceJob, job_id)
    if not job:
        not_found()
    job.status = payload.status
    db.commit()
    db.refresh(job)
    return job

@router.post("/quotations", response_model=QuotationOut, dependencies=[Depends(get_current_user)])
def create_quotation(payload: QuotationCreate, db: Session = Depends(get_db)):
    subtotal = sum(i.quantity * i.unit_price for i in payload.items)
    vat = max(subtotal - payload.discount, 0) * payload.vat_rate
    total = max(subtotal - payload.discount, 0) + vat
    q = Quotation(
        quotation_no=payload.quotation_no,
        service_job_id=payload.service_job_id,
        subtotal=subtotal,
        discount=payload.discount,
        vat=vat,
        total=total,
    )
    for i in payload.items:
        q.items.append(QuotationItem(**i.model_dump(), line_total=i.quantity * i.unit_price))
    db.add(q)
    db.commit()
    db.refresh(q)
    return q

@router.patch("/quotations/{quotation_id}/approve", response_model=QuotationOut, dependencies=[Depends(get_current_user)])
def approve_quotation(quotation_id: int, db: Session = Depends(get_db)):
    q = db.get(Quotation, quotation_id)
    if not q:
        not_found()
    q.status = QuotationStatus.APPROVED
    job = db.get(ServiceJob, q.service_job_id)
    if job:
        job.status = JobStatus.APPROVED
        job.total_amount = q.total
    db.commit()
    db.refresh(q)
    return q

@router.get("/quotations", response_model=list[QuotationOut], dependencies=[Depends(get_current_user)])
def list_quotations(db: Session = Depends(get_db)):
    return db.execute(select(Quotation).order_by(Quotation.id.desc())).scalars().all()

@router.post("/work-orders", response_model=WorkOrderOut, dependencies=[Depends(get_current_user)])
def create_work_order(payload: WorkOrderCreate, db: Session = Depends(get_db)):
    wo = WorkOrder(**payload.model_dump(exclude={"tasks"}))
    for t in payload.tasks:
        wo.tasks.append(WorkOrderTask(**t.model_dump()))
    db.add(wo)
    db.commit()
    db.refresh(wo)
    return wo

@router.patch("/work-orders/{work_order_id}/start", response_model=WorkOrderOut, dependencies=[Depends(get_current_user)])
def start_work_order(work_order_id: int, db: Session = Depends(get_db)):
    wo = db.get(WorkOrder, work_order_id)
    if not wo:
        not_found()
    from datetime import datetime
    wo.status = WorkOrderStatus.IN_PROGRESS
    wo.actual_start_at = datetime.utcnow()
    job = db.get(ServiceJob, wo.service_job_id)
    if job:
        job.status = JobStatus.IN_REPAIR
    db.commit()
    db.refresh(wo)
    return wo

@router.patch("/work-orders/{work_order_id}/complete", response_model=WorkOrderOut, dependencies=[Depends(get_current_user)])
def complete_work_order(work_order_id: int, db: Session = Depends(get_db)):
    wo = db.get(WorkOrder, work_order_id)
    if not wo:
        not_found()
    from datetime import datetime
    wo.status = WorkOrderStatus.COMPLETED
    wo.actual_end_at = datetime.utcnow()
    job = db.get(ServiceJob, wo.service_job_id)
    if job:
        job.status = JobStatus.QC
    db.commit()
    db.refresh(wo)
    return wo

@router.get("/work-orders", response_model=list[WorkOrderOut], dependencies=[Depends(get_current_user)])
def list_work_orders(db: Session = Depends(get_db)):
    return db.execute(select(WorkOrder).order_by(WorkOrder.id.desc())).scalars().all()

@router.post("/warranty-claims", response_model=WarrantyClaimOut, dependencies=[Depends(get_current_user)])
def create_warranty_claim(payload: ClaimCreate, db: Session = Depends(get_db)):
    claim = WarrantyClaim(**payload.model_dump())
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim

@router.post("/invoices", response_model=InvoiceOut, dependencies=[Depends(get_current_user)])
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db)):
    subtotal = sum(i.quantity * i.unit_price for i in payload.items)
    vat = max(subtotal - payload.discount, 0) * payload.vat_rate
    total = max(subtotal - payload.discount, 0) + vat
    inv = Invoice(
        invoice_no=payload.invoice_no,
        service_job_id=payload.service_job_id,
        customer_id=payload.customer_id,
        subtotal=subtotal,
        discount=payload.discount,
        vat=vat,
        total=total,
    )
    for i in payload.items:
        inv.items.append(InvoiceItem(**i.model_dump(), line_total=i.quantity * i.unit_price))
    job = db.get(ServiceJob, payload.service_job_id)
    if job:
        job.status = JobStatus.INVOICED
        job.total_amount = total
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return inv

@router.get("/invoices", response_model=list[InvoiceOut], dependencies=[Depends(get_current_user)])
def list_invoices(db: Session = Depends(get_db)):
    return db.execute(select(Invoice).order_by(Invoice.id.desc())).scalars().all()

@router.post("/payments", response_model=PaymentOut, dependencies=[Depends(get_current_user)])
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db)):
    pay = Payment(**payload.model_dump())
    inv = db.get(Invoice, payload.invoice_id)
    if not inv:
        not_found()
    db.add(pay)
    db.flush()
    total_paid = db.execute(select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.invoice_id == payload.invoice_id)).scalar_one()
    if float(total_paid) >= float(inv.total):
        inv.status = PaymentStatus.PAID
        job = db.get(ServiceJob, inv.service_job_id)
        if job:
            job.payment_status = PaymentStatus.PAID
            job.status = JobStatus.PAID
    elif float(total_paid) > 0:
        inv.status = PaymentStatus.PARTIAL
    db.commit()
    db.refresh(pay)
    return pay

@router.get("/dashboard/summary", dependencies=[Depends(get_current_user)])
def dashboard_summary(db: Session = Depends(get_db)):
    total_jobs = db.execute(select(func.count(ServiceJob.id))).scalar_one()
    open_jobs = db.execute(select(func.count(ServiceJob.id)).where(ServiceJob.status.notin_([JobStatus.CLOSED, JobStatus.CANCELLED, JobStatus.DELIVERED]))).scalar_one()
    today_revenue = db.execute(select(func.coalesce(func.sum(Payment.amount), 0))).scalar_one()
    waiting_approval = db.execute(select(func.count(ServiceJob.id)).where(ServiceJob.status == JobStatus.WAITING_APPROVAL)).scalar_one()
    waiting_parts = db.execute(select(func.count(ServiceJob.id)).where(ServiceJob.status == JobStatus.WAITING_PARTS)).scalar_one()
    return {
        "total_jobs": total_jobs,
        "open_jobs": open_jobs,
        "total_payment_received": float(today_revenue),
        "waiting_approval": waiting_approval,
        "waiting_parts": waiting_parts,
    }

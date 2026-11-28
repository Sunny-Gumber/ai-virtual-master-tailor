"""Customer profile CRUD routes with strict owner-level isolation and RBAC."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_owned_customer_or_404, require_permission
from app.core.audit import record_audit_event
from app.core.database import get_db
from app.core.security import Permission
from app.models.customer import Customer
from app.models.measurement import MeasurementRecord
from app.models.user import User
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["Customers"])


def _enrich_customer(db: Session, customer: Customer) -> CustomerResponse:
    stats = db.execute(
        select(
            func.count(MeasurementRecord.id),
            func.max(MeasurementRecord.updated_at),
        ).where(
            MeasurementRecord.customer_id == customer.id,
            MeasurementRecord.owner_user_id == customer.owner_user_id,
        )
    ).one()
    resp = CustomerResponse.model_validate(customer)
    resp.measurement_count = int(stats[0] or 0)
    resp.latest_measurement_at = stats[1]
    return resp


@router.get("", response_model=list[CustomerResponse])
def list_customers(
    search: str | None = Query(default=None, max_length=120),
    include_archived: bool = Query(default=False),
    current_user: User = Depends(require_permission(Permission.CUSTOMERS_READ)),
    db: Session = Depends(get_db),
) -> list[CustomerResponse]:
    stmt = select(Customer).where(Customer.owner_user_id == current_user.id)
    if not include_archived:
        stmt = stmt.where(Customer.is_archived.is_(False))
    if search and search.strip():
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            Customer.full_name.ilike(term)
            | Customer.phone.ilike(term)
            | Customer.email.ilike(term)
        )
    stmt = stmt.order_by(Customer.updated_at.desc())
    customers = list(db.scalars(stmt).all())
    return [_enrich_customer(db, c) for c in customers]


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    request: Request,
    current_user: User = Depends(require_permission(Permission.CUSTOMERS_WRITE)),
    db: Session = Depends(get_db),
) -> CustomerResponse:
    customer = Customer(
        owner_user_id=current_user.id,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip() if payload.phone else None,
        email=str(payload.email).strip().lower() if payload.email else None,
        gender_preference=payload.gender_preference,
        age_group=payload.age_group,
        fitting_preference=payload.fitting_preference,
        fitting_notes=payload.fitting_notes.strip() if payload.fitting_notes else None,
        extension_metadata=payload.extension_metadata,
    )
    db.add(customer)
    db.flush()

    record_audit_event(
        db,
        action="customer.created",
        resource_type="customer",
        resource_id=customer.id,
        user_id=current_user.id,
        request=request,
        metadata={"gender_preference": customer.gender_preference},
    )
    db.commit()
    db.refresh(customer)
    return _enrich_customer(db, customer)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: UUID,
    current_user: User = Depends(require_permission(Permission.CUSTOMERS_READ)),
    db: Session = Depends(get_db),
) -> CustomerResponse:
    customer = get_owned_customer_or_404(db, customer_id, current_user)
    return _enrich_customer(db, customer)


@router.patch("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: UUID,
    payload: CustomerUpdate,
    request: Request,
    current_user: User = Depends(require_permission(Permission.CUSTOMERS_WRITE)),
    db: Session = Depends(get_db),
) -> CustomerResponse:
    customer = get_owned_customer_or_404(db, customer_id, current_user)
    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "full_name" and value is not None:
            setattr(customer, field, value.strip())
        elif field == "phone" and value is not None:
            setattr(customer, field, value.strip() or None)
        elif field == "email" and value is not None:
            setattr(customer, field, str(value).strip().lower())
        elif field == "fitting_notes" and value is not None:
            setattr(customer, field, value.strip() or None)
        else:
            setattr(customer, field, value)

    record_audit_event(
        db,
        action="customer.updated",
        resource_type="customer",
        resource_id=customer.id,
        user_id=current_user.id,
        request=request,
        metadata={"changed_fields": sorted(update_data.keys())},
    )
    db.commit()
    db.refresh(customer)
    return _enrich_customer(db, customer)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: UUID,
    request: Request,
    current_user: User = Depends(require_permission(Permission.CUSTOMERS_DELETE)),
    db: Session = Depends(get_db),
) -> None:
    customer = get_owned_customer_or_404(db, customer_id, current_user)
    record_audit_event(
        db,
        action="customer.deleted",
        resource_type="customer",
        resource_id=customer.id,
        user_id=current_user.id,
        request=request,
    )
    db.delete(customer)
    db.commit()

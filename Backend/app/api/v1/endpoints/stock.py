
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.stock_record import StockRecord
from app.models.user import User
from app.schemas.stock import (
    StockRecordCreate,
    StockRecordUpdate,
    StockRecordResponse
)
from app.core.permissions import (
    require_admin,
    require_regional_user,
    require_authenticated_user
)

router = APIRouter()


# CREATE STOCK RECORD
@router.post(
    "/",
    response_model=StockRecordResponse,
    status_code=status.HTTP_201_CREATED
)
def create_stock_record(
    stock_data: StockRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_authenticated_user)
):
    # Regional users can only create stock in their assigned region.
    if current_user.role == "regional_user":
        if current_user.region_id is None:
            raise HTTPException(
                status_code=403,
                detail="Your account is not assigned to a region."
            )
        region_id = current_user.region_id
    else:
        if stock_data.region_id is None:
            raise HTTPException(
                status_code=400,
                detail="Admin must provide a region_id."
            )
        region_id = stock_data.region_id

    from app.models.region import Region

    region = db.query(Region).filter(
        Region.id == region_id,
        Region.is_active == True
    ).first()

    if not region:
        raise HTTPException(
            status_code=404,
            detail="Active region not found."
        )

    new_record = StockRecord(
        region_id=region_id,
        medical_item_name=stock_data.medical_item_name,
        item_category=stock_data.item_category,
        criticality_level=stock_data.criticality_level,
        current_stock_units=stock_data.current_stock_units,
        monthly_demand_units=stock_data.monthly_demand_units,
        lead_time_days=stock_data.lead_time_days,
        shelf_life_months=stock_data.shelf_life_months,
        near_expiry_units=stock_data.near_expiry_units,
        in_transit_units=stock_data.in_transit_units,
        warehouse_capacity_units=stock_data.warehouse_capacity_units,
        is_active=True
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return new_record


# VIEW STOCK RECORDS
@router.get(
    "/",
    response_model=list[StockRecordResponse]
)
def get_stock_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_authenticated_user)
):
    query = db.query(StockRecord).filter(
        StockRecord.is_active == True
    )

    if current_user.role == "regional_user":
        if current_user.region_id is None:
            raise HTTPException(
                status_code=403,
                detail="Your account is not assigned to a region."
            )

        query = query.filter(
            StockRecord.region_id == current_user.region_id
        )

    return query.order_by(StockRecord.id.desc()).all()


# VIEW A SINGLE STOCK RECORD
@router.get(
    "/{stock_id}",
    response_model=StockRecordResponse
)
def get_stock_record(
    stock_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_authenticated_user)
):
    record = db.query(StockRecord).filter(
        StockRecord.id == stock_id,
        StockRecord.is_active == True
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Stock record not found."
        )

    if (
        current_user.role == "regional_user"
        and record.region_id != current_user.region_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot access stock from another region."
        )

    return record


# UPDATE STOCK RECORD
@router.put(
    "/{stock_id}",
    response_model=StockRecordResponse
)
def update_stock_record(
    stock_id: int,
    stock_data: StockRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_authenticated_user)
):
    record = db.query(StockRecord).filter(
        StockRecord.id == stock_id,
        StockRecord.is_active == True
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Stock record not found."
        )

    if (
        current_user.role == "regional_user"
        and (
            current_user.region_id is None
            or record.region_id != current_user.region_id
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot update stock from another region."
        )

    update_data = stock_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)

    return record


# SOFT DELETE STOCK RECORD - ADMIN ONLY
@router.delete(
    "/{stock_id}",
    status_code=status.HTTP_200_OK
)
def deactivate_stock_record(
    stock_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    record = db.query(StockRecord).filter(
        StockRecord.id == stock_id,
        StockRecord.is_active == True
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Stock record not found."
        )

    record.is_active = False

    db.commit()

    return {
        "message": "Stock record deactivated successfully.",
        "stock_id": stock_id
    }

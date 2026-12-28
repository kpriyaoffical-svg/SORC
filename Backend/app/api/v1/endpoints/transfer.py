
"""
SOGR - Transfer Management API
Handles creation, dispatch and receipt of medical stock transfers.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.transfer import Transfer
from app.models.redistribution import RedistributionRequest
from app.models.stock_record import StockRecord
from app.models.user import User

from app.api.v1.endpoints.auth import get_current_user
from app.core.permissions import require_admin

from app.schemas.transfer import (
    TransferCreate,
    TransferDispatch,
    TransferReceive,
    TransferResponse
)


router = APIRouter()


# ---------------------------------------------------------
# CREATE TRANSFER
# Admin only
# ---------------------------------------------------------

@router.post(
    "/",
    response_model=TransferResponse,
    status_code=status.HTTP_201_CREATED
)
def create_transfer(
    transfer_data: TransferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):

    # Find the linked redistribution request.
    request = db.query(RedistributionRequest).filter(
        RedistributionRequest.id ==
        transfer_data.redistribution_request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Redistribution request not found."
        )

    # Only approved requests can create transfers.
    if request.status != "approved":
        raise HTTPException(
            status_code=400,
            detail="Only approved redistribution requests can create transfers."
        )

    if not request.approved_quantity or request.approved_quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Approved quantity must be greater than zero."
        )

    # Prevent duplicate transfers.
    existing_transfer = db.query(Transfer).filter(
        Transfer.redistribution_request_id == request.id
    ).first()

    if existing_transfer:
        raise HTTPException(
            status_code=400,
            detail="A transfer already exists for this redistribution request."
        )

    # Find the source region stock.
    source_stock = db.query(StockRecord).filter(
        StockRecord.region_id == request.source_region_id,
        StockRecord.medical_item_name == request.medical_item_name,
        StockRecord.item_category == request.item_category,
        StockRecord.is_active.is_(True)
    ).first()

    if not source_stock:
        raise HTTPException(
            status_code=404,
            detail="Matching source stock record not found."
        )

    if source_stock.current_stock_units < request.approved_quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock in the source region."
        )

    # Create the transfer record.
    new_transfer = Transfer(
        redistribution_request_id=request.id,
        stock_record_id=source_stock.id,
        source_region_id=request.source_region_id,
        destination_region_id=request.destination_region_id,
        transfer_quantity=request.approved_quantity,
        received_quantity=None,
        status="scheduled",
        tracking_reference=transfer_data.tracking_reference,
        remarks=transfer_data.remarks,
        initiated_by=current_user.id
    )

    db.add(new_transfer)
    db.commit()
    db.refresh(new_transfer)

    return new_transfer


# ---------------------------------------------------------
# LIST TRANSFERS
# Admin sees all.
# Regional users see transfers involving their region.
# ---------------------------------------------------------

@router.get(
    "/",
    response_model=list[TransferResponse]
)
def list_transfers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(Transfer)

    if current_user.role == "regional_user":

        if current_user.region_id is None:
            raise HTTPException(
                status_code=403,
                detail="Your account is not assigned to a region."
            )

        query = query.filter(
            (Transfer.source_region_id == current_user.region_id) |
            (Transfer.destination_region_id == current_user.region_id)
        )

    elif current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to view transfers."
        )

    return query.order_by(Transfer.created_at.desc()).all()


# ---------------------------------------------------------
# GET TRANSFER DETAILS
# ---------------------------------------------------------

@router.get(
    "/{transfer_id}",
    response_model=TransferResponse
)
def get_transfer(
    transfer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    transfer = db.query(Transfer).filter(
        Transfer.id == transfer_id
    ).first()

    if not transfer:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found."
        )

    if current_user.role == "regional_user":

        if current_user.region_id not in (
            transfer.source_region_id,
            transfer.destination_region_id
        ):
            raise HTTPException(
                status_code=403,
                detail="You cannot access this transfer."
            )

    elif current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to view this transfer."
        )

    return transfer


# ---------------------------------------------------------
# DISPATCH TRANSFER
# Admin only.
# Source stock is deducted exactly once.
# In-transit stock is increased.
# ---------------------------------------------------------

@router.put(
    "/{transfer_id}/dispatch",
    response_model=TransferResponse
)
def dispatch_transfer(
    transfer_id: int,
    dispatch_data: TransferDispatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):

    transfer = db.query(Transfer).filter(
        Transfer.id == transfer_id
    ).first()

    if not transfer:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found."
        )

    # Prevent duplicate dispatch.
    if transfer.status != "scheduled":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled transfers can be dispatched."
        )

    source_stock = db.query(StockRecord).filter(
        StockRecord.id == transfer.stock_record_id,
        StockRecord.is_active.is_(True)
    ).first()

    if not source_stock:
        raise HTTPException(
            status_code=404,
            detail="Source stock record not found or inactive."
        )

    if source_stock.region_id != transfer.source_region_id:
        raise HTTPException(
            status_code=400,
            detail="Source stock region does not match the transfer."
        )

    if source_stock.current_stock_units < transfer.transfer_quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient source stock for dispatch."
        )

    # Deduct source stock exactly once.
    source_stock.current_stock_units -= transfer.transfer_quantity

    # Track the quantity currently in transit.
    source_stock.in_transit_units += transfer.transfer_quantity

    # Update transfer status.
    transfer.status = "in_transit"
    transfer.dispatched_at = datetime.now(timezone.utc)

    if dispatch_data.tracking_reference:
        transfer.tracking_reference = (
            dispatch_data.tracking_reference
        )

    if dispatch_data.remarks:
        transfer.remarks = dispatch_data.remarks

    db.commit()
    db.refresh(transfer)

    return transfer


# ---------------------------------------------------------
# RECEIVE TRANSFER
# Admin or destination regional user.
# In-transit stock is deducted.
# Destination stock is increased exactly once.
# ---------------------------------------------------------

@router.put(
    "/{transfer_id}/receive",
    response_model=TransferResponse
)
def receive_transfer(
    transfer_id: int,
    receive_data: TransferReceive,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    transfer = db.query(Transfer).filter(
        Transfer.id == transfer_id
    ).first()

    if not transfer:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found."
        )

    # Authorization check.
    if current_user.role == "regional_user":

        if current_user.region_id != transfer.destination_region_id:
            raise HTTPException(
                status_code=403,
                detail="Only the destination region can confirm receipt."
            )

    elif current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to receive transfers."
        )

    # Prevent receiving transfers that are not in transit.
    if transfer.status != "in_transit":
        raise HTTPException(
            status_code=400,
            detail="Only in-transit transfers can be received."
        )

    # Current implementation does not support partial receipts.
    if receive_data.received_quantity != transfer.transfer_quantity:
        raise HTTPException(
            status_code=400,
            detail=(
                "For this initial implementation, received quantity "
                "must equal the dispatched transfer quantity."
            )
        )

    # Find the original source stock record.
    source_stock = db.query(StockRecord).filter(
        StockRecord.id == transfer.stock_record_id
    ).first()

    if not source_stock:
        raise HTTPException(
            status_code=404,
            detail="Original stock record not found."
        )

    # Verify that the dispatched quantity is available in transit.
    if source_stock.in_transit_units < transfer.transfer_quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient in-transit stock to complete this transfer."
        )

    # Deduct received quantity from source in-transit stock.
    source_stock.in_transit_units -= receive_data.received_quantity

    # Find an existing destination stock record.
    destination_stock = db.query(StockRecord).filter(
        StockRecord.region_id == transfer.destination_region_id,
        StockRecord.medical_item_name == source_stock.medical_item_name,
        StockRecord.item_category == source_stock.item_category,
        StockRecord.is_active.is_(True)
    ).first()

    if destination_stock:

        # Increase existing destination inventory.
        destination_stock.current_stock_units += (
            receive_data.received_quantity
        )

    else:

        # Create a new destination inventory record.
        destination_stock = StockRecord(
            region_id=transfer.destination_region_id,
            medical_item_name=source_stock.medical_item_name,
            item_category=source_stock.item_category,
            criticality_level=source_stock.criticality_level,
            current_stock_units=receive_data.received_quantity,
            monthly_demand_units=source_stock.monthly_demand_units,
            lead_time_days=source_stock.lead_time_days,
            shelf_life_months=source_stock.shelf_life_months,
            near_expiry_units=0,
            in_transit_units=0,
            warehouse_capacity_units=source_stock.warehouse_capacity_units,
            is_active=True
        )

        db.add(destination_stock)

    # Update transfer details.
    transfer.received_quantity = receive_data.received_quantity
    transfer.status = "completed"
    transfer.completed_by = current_user.id
    transfer.completed_at = datetime.now(timezone.utc)

    if receive_data.remarks:
        transfer.remarks = receive_data.remarks

    # Complete the linked redistribution request.
    redistribution_request = db.query(
        RedistributionRequest
    ).filter(
        RedistributionRequest.id ==
        transfer.redistribution_request_id
    ).first()

    if redistribution_request:
        redistribution_request.status = "completed"

    # Save all inventory and transfer changes together.
    db.commit()
    db.refresh(transfer)

    return transfer

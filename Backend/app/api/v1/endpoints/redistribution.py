
"""
SOGR - Redistribution Request API

Features:
1. Create redistribution requests.
2. List redistribution requests.
3. View individual requests.
4. Admin approval and rejection.
5. Validate source stock availability.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.models.redistribution import RedistributionRequest
from app.models.region import Region
from app.models.stock_record import StockRecord
from app.models.user import User

from app.schemas.redistribution import (
    RedistributionRequestCreate,
    RedistributionReview,
    RedistributionRequestResponse
)

from app.api.v1.endpoints.auth import get_current_user
from app.core.permissions import require_admin


router = APIRouter()


# ============================================================
# 1. CREATE REDISTRIBUTION REQUEST
# ============================================================

@router.post(
    "/",
    response_model=RedistributionRequestResponse,
    status_code=status.HTTP_201_CREATED
)
def create_redistribution_request(
    request_data: RedistributionRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Regional users can request stock only for their own region.
    if current_user.role == "regional_user":

        if current_user.region_id is None:
            raise HTTPException(
                status_code=400,
                detail="Your account is not assigned to a region."
            )

        if request_data.destination_region_id != current_user.region_id:
            raise HTTPException(
                status_code=403,
                detail="You can request stock only for your assigned region."
            )

    # Validate source and destination.
    if request_data.source_region_id == request_data.destination_region_id:
        raise HTTPException(
            status_code=400,
            detail="Source and destination regions must be different."
        )

    source_region = db.query(Region).filter(
        Region.id == request_data.source_region_id,
        Region.is_active == True
    ).first()

    destination_region = db.query(Region).filter(
        Region.id == request_data.destination_region_id,
        Region.is_active == True
    ).first()

    if not source_region or not destination_region:
        raise HTTPException(
            status_code=404,
            detail="Source or destination region not found or inactive."
        )

    # Check whether the requested item exists in the source region.
    source_stock = db.query(StockRecord).filter(
        StockRecord.region_id == request_data.source_region_id,
        StockRecord.medical_item_name == request_data.medical_item_name,
        StockRecord.item_category == request_data.item_category,
        StockRecord.is_active == True
    ).first()

    if not source_stock:
        raise HTTPException(
            status_code=404,
            detail="Requested medical item is not available in the source region."
        )

    if source_stock.current_stock_units <= 0:
        raise HTTPException(
            status_code=400,
            detail="No stock is currently available in the source region."
        )

    # Create the request.
    new_request = RedistributionRequest(
        source_region_id=request_data.source_region_id,
        destination_region_id=request_data.destination_region_id,
        medical_item_name=request_data.medical_item_name,
        item_category=request_data.item_category,
        requested_quantity=request_data.requested_quantity,
        approved_quantity=None,
        status="pending",
        requested_by=current_user.id,
        remarks=request_data.remarks
    )

    try:
        db.add(new_request)
        db.commit()
        db.refresh(new_request)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to create redistribution request."
        )

    return new_request


# ============================================================
# 2. LIST REDISTRIBUTION REQUESTS
# ============================================================

@router.get(
    "/",
    response_model=list[RedistributionRequestResponse]
)
def list_redistribution_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(RedistributionRequest)

    # Regional users see only requests for their assigned region.
    if current_user.role == "regional_user":

        if current_user.region_id is None:
            return []

        query = query.filter(
            RedistributionRequest.destination_region_id
            == current_user.region_id
        )

    return query.order_by(
        RedistributionRequest.requested_at.desc()
    ).all()


# ============================================================
# 3. GET INDIVIDUAL REDISTRIBUTION REQUEST
# ============================================================

@router.get(
    "/{request_id}",
    response_model=RedistributionRequestResponse
)
def get_redistribution_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    redistribution_request = db.query(
        RedistributionRequest
    ).filter(
        RedistributionRequest.id == request_id
    ).first()

    if not redistribution_request:
        raise HTTPException(
            status_code=404,
            detail="Redistribution request not found."
        )

    # Regional users can view only requests for their own region.
    if (
        current_user.role == "regional_user"
        and redistribution_request.destination_region_id
        != current_user.region_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot access this redistribution request."
        )

    return redistribution_request


# ============================================================
# 4. ADMIN APPROVES OR REJECTS REDISTRIBUTION REQUEST
# ============================================================

@router.put(
    "/{request_id}/review",
    response_model=RedistributionRequestResponse
)
def review_redistribution_request(
    request_id: int,
    review_data: RedistributionReview,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin)
):

    redistribution_request = db.query(
        RedistributionRequest
    ).filter(
        RedistributionRequest.id == request_id
    ).with_for_update().first()

    if not redistribution_request:
        raise HTTPException(
            status_code=404,
            detail="Redistribution request not found."
        )

    # Only pending requests can be reviewed.
    if redistribution_request.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending requests can be reviewed."
        )

    # --------------------------------------------------------
    # APPROVAL
    # --------------------------------------------------------

    if review_data.decision == "approved":

        if review_data.approved_quantity is None:
            raise HTTPException(
                status_code=400,
                detail="Approved quantity is required."
            )

        if (
            review_data.approved_quantity
            > redistribution_request.requested_quantity
        ):
            raise HTTPException(
                status_code=400,
                detail="Approved quantity cannot exceed requested quantity."
            )

        # Recheck source stock availability at approval time.
        source_stock = db.query(StockRecord).filter(
            StockRecord.region_id
            == redistribution_request.source_region_id,

            StockRecord.medical_item_name
            == redistribution_request.medical_item_name,

            StockRecord.item_category
            == redistribution_request.item_category,

            StockRecord.is_active == True
        ).with_for_update().first()

        if not source_stock:
            raise HTTPException(
                status_code=404,
                detail="Source stock record not found."
            )

        if (
            review_data.approved_quantity
            > source_stock.current_stock_units
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Insufficient source stock. Available: "
                    f"{source_stock.current_stock_units} units."
                )
            )

        redistribution_request.approved_quantity = (
            review_data.approved_quantity
        )

        redistribution_request.status = "approved"

        redistribution_request.rejection_reason = None

    # --------------------------------------------------------
    # REJECTION
    # --------------------------------------------------------

    else:

        if not review_data.rejection_reason or not review_data.rejection_reason.strip():
            raise HTTPException(
                status_code=400,
                detail="A rejection reason is required."
            )

        redistribution_request.approved_quantity = 0

        redistribution_request.status = "rejected"

        redistribution_request.rejection_reason = (
            review_data.rejection_reason.strip()
        )

    # --------------------------------------------------------
    # REVIEW INFORMATION
    # --------------------------------------------------------

    if review_data.remarks is not None:
        redistribution_request.remarks = review_data.remarks

    redistribution_request.reviewed_by = current_admin.id

    redistribution_request.reviewed_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(redistribution_request)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to review redistribution request."
        )

    return redistribution_request

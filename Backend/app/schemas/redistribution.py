
"""
SOGR - Redistribution Request Schemas
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class RedistributionRequestCreate(BaseModel):
    source_region_id: int = Field(gt=0)
    destination_region_id: int = Field(gt=0)

    medical_item_name: str = Field(min_length=1, max_length=150)
    item_category: str = Field(min_length=1, max_length=100)

    requested_quantity: int = Field(gt=0)

    remarks: Optional[str] = None


class RedistributionReview(BaseModel):
    decision: Literal["approved", "rejected"]

    approved_quantity: Optional[int] = Field(
        default=None,
        gt=0
    )

    rejection_reason: Optional[str] = None
    remarks: Optional[str] = None


class RedistributionRequestResponse(BaseModel):
    id: int

    source_region_id: int
    destination_region_id: int

    medical_item_name: str
    item_category: str

    requested_quantity: int
    approved_quantity: Optional[int]

    status: str

    requested_by: int
    reviewed_by: Optional[int]

    remarks: Optional[str]
    rejection_reason: Optional[str]

    requested_at: datetime
    reviewed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)

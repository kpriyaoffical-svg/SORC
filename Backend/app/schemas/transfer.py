
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TransferCreate(BaseModel):
    redistribution_request_id: int = Field(gt=0)
    tracking_reference: Optional[str] = Field(
        default=None,
        max_length=100
    )
    remarks: Optional[str] = None


class TransferDispatch(BaseModel):
    tracking_reference: Optional[str] = Field(
        default=None,
        max_length=100
    )
    remarks: Optional[str] = None


class TransferReceive(BaseModel):
    received_quantity: int = Field(gt=0)
    remarks: Optional[str] = None


class TransferResponse(BaseModel):
    id: int
    redistribution_request_id: int
    stock_record_id: int
    source_region_id: int
    destination_region_id: int
    transfer_quantity: int
    received_quantity: Optional[int]
    status: str
    tracking_reference: Optional[str]
    remarks: Optional[str]
    initiated_by: int
    completed_by: Optional[int]
    created_at: datetime
    dispatched_at: Optional[datetime]
    completed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)

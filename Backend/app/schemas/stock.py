from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


# Request schema for creating a stock record
class StockRecordCreate(BaseModel):

    region_id: int | None = Field(default=None, gt=0)

    medical_item_name: str = Field(
        min_length=2,
        max_length=150
    )

    item_category: str = Field(
        min_length=2,
        max_length=100
    )

    criticality_level: int = Field(
        ge=1,
        le=5
    )

    current_stock_units: int = Field(
        default=0,
        ge=0
    )

    monthly_demand_units: float = Field(
        default=0,
        ge=0
    )

    lead_time_days: int | None = Field(
        default=None,
        ge=0
    )

    shelf_life_months: float | None = Field(
        default=None,
        ge=0
    )

    near_expiry_units: int = Field(
        default=0,
        ge=0
    )

    in_transit_units: int = Field(
        default=0,
        ge=0
    )

    warehouse_capacity_units: int | None = Field(
        default=None,
        ge=0
    )


# Request schema for updating stock records
class StockRecordUpdate(BaseModel):

    medical_item_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    item_category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    criticality_level: int | None = Field(
        default=None,
        ge=1,
        le=5
    )

    current_stock_units: int | None = Field(
        default=None,
        ge=0
    )

    monthly_demand_units: float | None = Field(
        default=None,
        ge=0
    )

    lead_time_days: int | None = Field(
        default=None,
        ge=0
    )

    shelf_life_months: float | None = Field(
        default=None,
        ge=0
    )

    near_expiry_units: int | None = Field(
        default=None,
        ge=0
    )

    in_transit_units: int | None = Field(
        default=None,
        ge=0
    )

    warehouse_capacity_units: int | None = Field(
        default=None,
        ge=0
    )


# Response schema
class StockRecordResponse(BaseModel):

    id: int
    region_id: int
    medical_item_name: str
    item_category: str
    criticality_level: int

    current_stock_units: int
    monthly_demand_units: float

    lead_time_days: int | None
    shelf_life_months: float | None

    near_expiry_units: int
    in_transit_units: int

    warehouse_capacity_units: int | None

    is_active: bool

    created_at: datetime
    last_updated: datetime

    model_config = ConfigDict(from_attributes=True)
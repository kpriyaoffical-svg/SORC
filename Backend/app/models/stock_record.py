
"""
SOGR - Stock Record Database Model
Stores medical inventory information for each region.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


class StockRecord(Base):

    __tablename__ = "stock_records"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Region reference
    region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=False,
        index=True
    )

    # Medical item information
    medical_item_name = Column(
        String(150),
        nullable=False
    )

    item_category = Column(
        String(100),
        nullable=False
    )

    criticality_level = Column(
        Integer,
        nullable=False
    )

    # Inventory information
    current_stock_units = Column(
        Integer,
        nullable=False,
        default=0
    )

    monthly_demand_units = Column(
        Float,
        nullable=False,
        default=0
    )

    lead_time_days = Column(
        Integer,
        nullable=True
    )

    shelf_life_months = Column(
        Float,
        nullable=True
    )

    near_expiry_units = Column(
        Integer,
        nullable=False,
        default=0
    )

    # Additional inventory information
    in_transit_units = Column(
        Integer,
        nullable=False,
        default=0
    )

    warehouse_capacity_units = Column(
        Integer,
        nullable=True
    )

    # Record status
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    last_updated = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationship with region
    region = relationship("Region")

    def __repr__(self):
        return (
            f"<StockRecord(id={self.id}, "
            f"item='{self.medical_item_name}', "
            f"region_id={self.region_id})>"
        )

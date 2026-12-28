
"""
SOGR - Redistribution Request Database Model
Manages medical stock redistribution requests between regions.
"""

from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    Text,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


class RedistributionRequest(Base):

    __tablename__ = "redistribution_requests"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Source region (region providing surplus stock)
    source_region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=False,
        index=True
    )

    # Destination region (region requiring stock)
    destination_region_id = Column(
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

    # Requested stock quantity
    requested_quantity = Column(
        Integer,
        nullable=False
    )

    approved_quantity = Column(
        Integer,
        nullable=True
    )

    # Request status:
    # pending, approved, rejected, completed, cancelled
    status = Column(
        String(20),
        nullable=False,
        default="pending",
        index=True
    )

    # Request information
    requested_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    reviewed_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    remarks = Column(
        Text,
        nullable=True
    )

    rejection_reason = Column(
        Text,
        nullable=True
    )

    # Timestamps
    requested_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    reviewed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationships
    source_region = relationship(
        "Region",
        foreign_keys=[source_region_id]
    )

    destination_region = relationship(
        "Region",
        foreign_keys=[destination_region_id]
    )

    requester = relationship(
        "User",
        foreign_keys=[requested_by]
    )

    reviewer = relationship(
        "User",
        foreign_keys=[reviewed_by]
    )

    def __repr__(self):
        return (
            f"<RedistributionRequest("
            f"id={self.id}, "
            f"status='{self.status}', "
            f"quantity={self.requested_quantity})>"
        )

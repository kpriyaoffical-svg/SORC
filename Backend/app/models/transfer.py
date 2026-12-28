
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)

    redistribution_request_id = Column(
        Integer,
        ForeignKey("redistribution_requests.id"),
        nullable=False
    )

    stock_record_id = Column(
        Integer,
        ForeignKey("stock_records.id"),
        nullable=False
    )

    source_region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=False
    )

    destination_region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=False
    )

    transfer_quantity = Column(Integer, nullable=False)
    received_quantity = Column(Integer, nullable=True)

    status = Column(String(20), default="scheduled", nullable=False)

    tracking_reference = Column(String(100), unique=True, nullable=True)
    remarks = Column(Text, nullable=True)

    initiated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    completed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    dispatched_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    redistribution_request = relationship("RedistributionRequest")
    stock_record = relationship("StockRecord")

    source_region = relationship(
        "Region",
        foreign_keys=[source_region_id]
    )

    destination_region = relationship(
        "Region",
        foreign_keys=[destination_region_id]
    )

    initiator = relationship(
        "User",
        foreign_keys=[initiated_by]
    )

    completer = relationship(
        "User",
        foreign_keys=[completed_by]
    )


"""
SOGR - Prediction History Database Model
Stores ML-generated stockpile predictions.
"""

from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Prediction(Base):

    __tablename__ = "prediction_history"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # References
    stock_record_id = Column(
        Integer,
        ForeignKey("stock_records.id"),
        nullable=False,
        index=True
    )

    region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=False,
        index=True
    )

    # ML prediction details
    predicted_stockpile_units = Column(
        Float,
        nullable=False
    )

    current_stock_units = Column(
        Integer,
        nullable=False
    )

    shortage_units = Column(
        Float,
        nullable=False,
        default=0
    )

    surplus_units = Column(
        Float,
        nullable=False,
        default=0
    )

    # Classification: Low / Medium / High
    requirement_level = Column(
        String(20),
        nullable=True
    )

    # Model information
    model_name = Column(
        String(100),
        nullable=False
    )

    model_version = Column(
        String(50),
        nullable=True
    )

    # Prediction timestamp
    predicted_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    stock_record = relationship("StockRecord")
    region = relationship("Region")

    def __repr__(self):
        return (
            f"<Prediction(id={self.id}, "
            f"predicted_stockpile_units="
            f"{self.predicted_stockpile_units})>"
        )

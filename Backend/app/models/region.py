
"""
SOGR - Region Database Model
Stores geographical regions participating in stockpile management.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Region(Base):

    __tablename__ = "regions"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Region information
    region_name = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    region_code = Column(
        String(20),
        unique=True,
        nullable=False
    )

    state = Column(
        String(100),
        nullable=False
    )

    country = Column(
        String(100),
        nullable=False,
        default="India"
    )

    # Account status
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship with regional users
    users = relationship(
        "User",
        back_populates="region"
    )

    def __repr__(self):
        return (
            f"<Region(id={self.id}, "
            f"region_name='{self.region_name}', "
            f"region_code='{self.region_code}')>"
        )


"""
SOGR - User Database Model
Stores Admin and Regional User account information.
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import relationship

from app.database.connection import Base


class User(Base):

    __tablename__ = "users"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Basic user information
    full_name = Column(
        String(100),
        nullable=False
    )

    username = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        index=True,
        nullable=False
    )

    # Store hashed passwords only
    hashed_password = Column(
        String(255),
        nullable=False
    )

    # User role: admin or regional_user
    role = Column(
        String(20),
        nullable=False,
        default="regional_user"
    )

    # Foreign key linking user to region
    region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=True
    )

    # Relationship with Region model
    region = relationship(
        "Region",
        back_populates="users"
    )

    # Account status
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    # Account creation timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Account modification timestamp
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def __repr__(self):
        return (
            f"<User(id={self.id}, "
            f"username='{self.username}', "
            f"role='{self.role}')>"
        )

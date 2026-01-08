from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Integer, Float, Boolean, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SpyCat(Base):
    __tablename__ = "spy_cats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    years_of_experience: Mapped[int] = mapped_column(Integer, nullable=False)
    breed: Mapped[str] = mapped_column(String(100), nullable=False)
    salary: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(insert_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        insert_default=func.now(), onupdate=func.now()
    )

    missions: Mapped[List["Mission"]] = relationship(
        "Mission", back_populates="cat", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"SpyCat(id={self.id!r}, name={self.name!r}, breed={self.breed!r})"


class Mission(Base):
    __tablename__ = "missions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cat_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("spy_cats.id", ondelete="SET NULL"), nullable=True
    )
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(insert_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        insert_default=func.now(), onupdate=func.now()
    )

    cat: Mapped[Optional["SpyCat"]] = relationship("SpyCat", back_populates="missions")
    targets: Mapped[List["Target"]] = relationship(
        "Target", back_populates="mission", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Mission(id={self.id!r}, cat_id={self.cat_id!r}, is_complete={self.is_complete!r})"


class Target(Base):
    __tablename__ = "targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    mission_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("missions.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(insert_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        insert_default=func.now(), onupdate=func.now()
    )

    mission: Mapped["Mission"] = relationship("Mission", back_populates="targets")

    def __repr__(self) -> str:
        return f"Target(id={self.id!r}, name={self.name!r}, country={self.country!r}, is_complete={self.is_complete!r})"

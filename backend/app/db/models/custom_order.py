from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import CustomOrderStatus, FileKind
from app.db.types import pg_enum


class CustomOrder(Base):
    __tablename__ = "custom_orders"
    __table_args__ = (
        CheckConstraint(
            "quoted_price IS NULL OR quoted_price >= 0",
            name="quoted_price_non_negative",
        ),
        Index("ix_custom_orders_user_created", "user_id", "created_at"),
        Index("ix_custom_orders_status", "status"),
        Index("ix_custom_orders_manager_id", "manager_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    manager_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="SET NULL"),
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[CustomOrderStatus] = mapped_column(
        pg_enum(CustomOrderStatus, "custom_order_status"),
        nullable=False,
        server_default=CustomOrderStatus.NEW.value,
    )
    quoted_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    desired_deadline: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class CustomOrderFile(Base):
    __tablename__ = "custom_order_files"
    __table_args__ = (
        CheckConstraint("size_bytes > 0", name="size_bytes_positive"),
        Index("ix_custom_order_files_custom_order_id", "custom_order_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    custom_order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("custom_orders.id", ondelete="CASCADE"),
        nullable=False,
    )
    kind: Mapped[FileKind] = mapped_column(
        pg_enum(FileKind, "file_kind"),
        nullable=False,
    )
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(120))
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

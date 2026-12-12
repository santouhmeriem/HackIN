from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, Enum as SqlEnum, ForeignKey, Numeric, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Role(str, Enum):
    FARMER = "farmer"
    BUYER = "buyer"
    MANAGER = "manager"


class OrderStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DECLINED = "declined"


class ExportStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    ON_HOLD = "on_hold"


def enum_column(enum_class: type[Enum], name: str):
    return SqlEnum(
        enum_class,
        name=name,
        native_enum=False,
        values_callable=lambda members: [member.value for member in members],
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    full_name: Mapped[str] = mapped_column(String(120))
    organization_name: Mapped[str] = mapped_column(String(160))
    wilaya_code: Mapped[int | None] = mapped_column(nullable=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(enum_column(Role, "user_role"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    farmer_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    product: Mapped[str] = mapped_column(String(120), index=True)
    category: Mapped[str] = mapped_column(String(40), index=True)
    harvest_date: Mapped[date] = mapped_column(Date)
    wilaya_code: Mapped[int] = mapped_column()
    quantity_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    reserved_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    price_dzd_per_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    order_deadline: Mapped[date] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    farmer: Mapped[User] = relationship()


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    listing_id: Mapped[UUID] = mapped_column(ForeignKey("listings.id"), index=True)
    buyer_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    farmer_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    quantity_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    unit_price_dzd_per_kg: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    delivery_date: Mapped[date] = mapped_column(Date)
    delivery_wilaya_code: Mapped[int] = mapped_column()
    delivery_address: Mapped[str] = mapped_column(String(300))
    status: Mapped[OrderStatus] = mapped_column(enum_column(OrderStatus, "order_status"), default=OrderStatus.PENDING)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    listing: Mapped[Listing] = relationship()
    buyer: Mapped[User] = relationship(foreign_keys=[buyer_id])
    farmer: Mapped[User] = relationship(foreign_keys=[farmer_id])


class Season(Base):
    __tablename__ = "seasons"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SupplySnapshot(Base):
    __tablename__ = "supply_snapshots"
    __table_args__ = (
        UniqueConstraint("season_id", "region", "commodity", name="uq_snapshot_season_region_commodity"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    season_id: Mapped[UUID] = mapped_column(ForeignKey("seasons.id"), index=True)
    region: Mapped[str] = mapped_column(String(80), index=True)
    commodity: Mapped[str] = mapped_column(String(120), index=True)
    production_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    available_stock_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    domestic_demand_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    strategic_reserves_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    sales_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    distributed_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class DistributionTransfer(Base):
    __tablename__ = "distribution_transfers"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    commodity: Mapped[str] = mapped_column(String(120))
    source_region: Mapped[str] = mapped_column(String(80))
    target_region: Mapped[str] = mapped_column(String(80))
    quantity_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    rationale: Mapped[str] = mapped_column(String(240))
    explanation: Mapped[str] = mapped_column(Text)
    status: Mapped[ReviewStatus] = mapped_column(enum_column(ReviewStatus, "transfer_review_status"), default=ReviewStatus.PENDING)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    reviewed_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class ExportCandidate(Base):
    __tablename__ = "export_candidates"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    commodity: Mapped[str] = mapped_column(String(120))
    region: Mapped[str] = mapped_column(String(80))
    quantity_tonnes: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    status: Mapped[ExportStatus] = mapped_column(enum_column(ExportStatus, "export_review_status"), default=ExportStatus.PENDING)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    reviewed_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

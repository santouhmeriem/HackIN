from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.models import ExportStatus, OrderStatus, ReviewStatus, Role


class ReadModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    organization_name: str = Field(min_length=2, max_length=160)
    wilaya_code: int = Field(ge=1, le=58)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: Literal["farmer", "buyer"]


class UserRead(ReadModel):
    id: UUID
    full_name: str
    organization_name: str
    wilaya_code: int | None
    email: EmailStr
    role: Role
    created_at: datetime


class UserSummary(ReadModel):
    id: UUID
    full_name: str
    organization_name: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ListingFields(BaseModel):
    product: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=40)
    harvest_date: date
    wilaya_code: int = Field(ge=1, le=58)
    quantity_tonnes: Decimal = Field(gt=0, max_digits=14, decimal_places=3)
    price_dzd_per_kg: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    order_deadline: date
    notes: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def deadline_is_not_before_harvest(self):
        if self.order_deadline < self.harvest_date:
            raise ValueError("order_deadline must be on or after harvest_date")
        return self


class ListingCreate(ListingFields):
    pass


class ListingUpdate(BaseModel):
    product: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, min_length=2, max_length=40)
    harvest_date: date | None = None
    wilaya_code: int | None = Field(default=None, ge=1, le=58)
    quantity_tonnes: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=3)
    price_dzd_per_kg: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    order_deadline: date | None = None
    notes: str | None = Field(default=None, max_length=2000)
    is_active: bool | None = None


class ListingSummary(ReadModel):
    id: UUID
    product: str
    category: str
    wilaya_code: int
    quantity_tonnes: Decimal
    reserved_tonnes: Decimal
    price_dzd_per_kg: Decimal


class ListingRead(ReadModel):
    id: UUID
    product: str
    category: str
    harvest_date: date
    wilaya_code: int
    quantity_tonnes: Decimal
    reserved_tonnes: Decimal
    available_tonnes: Decimal
    price_dzd_per_kg: Decimal
    order_deadline: date
    notes: str | None
    is_active: bool
    created_at: datetime
    farmer: UserSummary


class OrderCreate(BaseModel):
    listing_id: UUID
    quantity_tonnes: Decimal = Field(gt=0, max_digits=14, decimal_places=3)
    delivery_date: date
    delivery_wilaya_code: int = Field(ge=1, le=58)
    delivery_address: str = Field(min_length=4, max_length=300)


class OrderDecision(BaseModel):
    status: Literal["accepted", "declined"]
    decision_note: str | None = Field(default=None, max_length=2000)


class OrderStatusUpdate(BaseModel):
    status: Literal["completed", "cancelled"]


class OrderRead(ReadModel):
    id: UUID
    listing_id: UUID
    buyer_id: UUID
    farmer_id: UUID
    quantity_tonnes: Decimal
    unit_price_dzd_per_kg: Decimal
    delivery_date: date
    delivery_wilaya_code: int
    delivery_address: str
    status: OrderStatus
    decision_note: str | None
    created_at: datetime
    updated_at: datetime
    listing: ListingSummary
    buyer: UserSummary
    farmer: UserSummary


class SeasonCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    start_date: date
    end_date: date
    is_active: bool = False

    @model_validator(mode="after")
    def end_is_not_before_start(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class SeasonRead(ReadModel):
    id: UUID
    name: str
    start_date: date
    end_date: date
    is_active: bool
    created_at: datetime


class SupplySnapshotCreate(BaseModel):
    season_id: UUID
    region: str = Field(min_length=2, max_length=80)
    commodity: str = Field(min_length=2, max_length=120)
    production_tonnes: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=3)
    available_stock_tonnes: Decimal = Field(ge=0, max_digits=14, decimal_places=3)
    domestic_demand_tonnes: Decimal = Field(ge=0, max_digits=14, decimal_places=3)
    strategic_reserves_tonnes: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=3)
    sales_tonnes: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=3)
    distributed_tonnes: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=3)


class SupplySnapshotRead(ReadModel):
    id: UUID
    season_id: UUID
    region: str
    commodity: str
    production_tonnes: Decimal
    available_stock_tonnes: Decimal
    domestic_demand_tonnes: Decimal
    strategic_reserves_tonnes: Decimal
    sales_tonnes: Decimal
    distributed_tonnes: Decimal
    created_at: datetime


class TransferCreate(BaseModel):
    commodity: str = Field(min_length=2, max_length=120)
    source_region: str = Field(min_length=2, max_length=80)
    target_region: str = Field(min_length=2, max_length=80)
    quantity_tonnes: Decimal = Field(gt=0, max_digits=14, decimal_places=3)
    rationale: str = Field(min_length=2, max_length=240)
    explanation: str = Field(min_length=2, max_length=4000)

    @model_validator(mode="after")
    def regions_must_differ(self):
        if self.source_region.casefold() == self.target_region.casefold():
            raise ValueError("source_region and target_region must differ")
        return self


class TransferDecision(BaseModel):
    status: Literal["approved", "declined"]
    decision_note: str | None = Field(default=None, max_length=2000)


class TransferRead(ReadModel):
    id: UUID
    commodity: str
    source_region: str
    target_region: str
    quantity_tonnes: Decimal
    rationale: str
    explanation: str
    status: ReviewStatus
    decision_note: str | None
    created_at: datetime
    updated_at: datetime


class ExportCandidateCreate(BaseModel):
    commodity: str = Field(min_length=2, max_length=120)
    region: str = Field(min_length=2, max_length=80)
    quantity_tonnes: Decimal = Field(gt=0, max_digits=14, decimal_places=3)


class ExportDecision(BaseModel):
    status: Literal["approved", "on_hold"]
    decision_note: str | None = Field(default=None, max_length=2000)


class ExportCandidateRead(ReadModel):
    id: UUID
    commodity: str
    region: str
    quantity_tonnes: Decimal
    status: ExportStatus
    decision_note: str | None
    created_at: datetime
    updated_at: datetime

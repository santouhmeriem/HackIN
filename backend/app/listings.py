from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.dependencies import CurrentUser, DatabaseSession, require_roles
from app.models import Listing, Role
from app.schemas import ListingCreate, ListingRead, ListingUpdate


router = APIRouter(prefix="/api/listings", tags=["listings"])


def get_listing(db: DatabaseSession, listing_id: UUID) -> Listing:
    listing = db.scalar(
        select(Listing).options(joinedload(Listing.farmer)).where(Listing.id == listing_id)
    )
    if listing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")
    return listing


def to_listing_read(listing: Listing) -> ListingRead:
    return ListingRead(
        id=listing.id,
        product=listing.product,
        category=listing.category,
        harvest_date=listing.harvest_date,
        wilaya_code=listing.wilaya_code,
        quantity_tonnes=listing.quantity_tonnes,
        reserved_tonnes=listing.reserved_tonnes,
        available_tonnes=listing.quantity_tonnes - listing.reserved_tonnes,
        price_dzd_per_kg=listing.price_dzd_per_kg,
        order_deadline=listing.order_deadline,
        notes=listing.notes,
        is_active=listing.is_active,
        created_at=listing.created_at,
        farmer=listing.farmer,
    )


@router.get("", response_model=list[ListingRead])
def list_listings(
    db: DatabaseSession,
    q: Annotated[str | None, Query(max_length=120)] = None,
    wilaya_code: Annotated[int | None, Query(ge=1, le=58)] = None,
    category: Annotated[str | None, Query(max_length=40)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ListingRead]:
    query = (
        select(Listing)
        .options(joinedload(Listing.farmer))
        .where(
            Listing.is_active.is_(True),
            Listing.order_deadline >= date.today(),
            Listing.quantity_tonnes > Listing.reserved_tonnes,
        )
    )
    if q:
        query = query.where(Listing.product.ilike(f"%{q.strip()}%"))
    if wilaya_code is not None:
        query = query.where(Listing.wilaya_code == wilaya_code)
    if category:
        query = query.where(Listing.category.ilike(category.strip()))
    listings = db.scalars(query.order_by(Listing.created_at.desc()).limit(limit).offset(offset)).all()
    return [to_listing_read(listing) for listing in listings]


@router.get("/mine", response_model=list[ListingRead])
def list_my_listings(
    db: DatabaseSession,
    farmer: Annotated[CurrentUser, Depends(require_roles(Role.FARMER))],
) -> list[ListingRead]:
    listings = db.scalars(
        select(Listing)
        .options(joinedload(Listing.farmer))
        .where(Listing.farmer_id == farmer.id)
        .order_by(Listing.created_at.desc())
    ).all()
    return [to_listing_read(listing) for listing in listings]


@router.get("/{listing_id}", response_model=ListingRead)
def read_listing(listing_id: UUID, db: DatabaseSession) -> ListingRead:
    listing = get_listing(db, listing_id)
    if not listing.is_active or listing.order_deadline < date.today():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing is not available")
    return to_listing_read(listing)


@router.post("", response_model=ListingRead, status_code=status.HTTP_201_CREATED)
def create_listing(
    payload: ListingCreate,
    db: DatabaseSession,
    farmer: Annotated[CurrentUser, Depends(require_roles(Role.FARMER))],
) -> ListingRead:
    listing = Listing(farmer_id=farmer.id, **payload.model_dump())
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return to_listing_read(get_listing(db, listing.id))


@router.patch("/{listing_id}", response_model=ListingRead)
def update_listing(
    listing_id: UUID,
    payload: ListingUpdate,
    db: DatabaseSession,
    farmer: Annotated[CurrentUser, Depends(require_roles(Role.FARMER))],
) -> ListingRead:
    listing = get_listing(db, listing_id)
    if listing.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own listings")

    updates = payload.model_dump(exclude_unset=True)
    if any(value is None for key, value in updates.items() if key != "notes"):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Listing fields cannot be null")
    harvest_date = updates.get("harvest_date", listing.harvest_date)
    order_deadline = updates.get("order_deadline", listing.order_deadline)
    if order_deadline < harvest_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Order deadline cannot precede harvest date",
        )
    if "quantity_tonnes" in updates and updates["quantity_tonnes"] < listing.reserved_tonnes:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Quantity cannot be lower than already reserved stock")

    for field, value in updates.items():
        setattr(listing, field, value)
    db.commit()
    db.refresh(listing)
    return to_listing_read(get_listing(db, listing.id))


@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_listing(
    listing_id: UUID,
    db: DatabaseSession,
    farmer: Annotated[CurrentUser, Depends(require_roles(Role.FARMER))],
) -> None:
    listing = get_listing(db, listing_id)
    if listing.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only remove your own listings")
    listing.is_active = False
    db.commit()

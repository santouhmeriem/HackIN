from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from app.dependencies import CurrentUser, DatabaseSession, require_roles
from app.models import Listing, Order, OrderStatus, Role
from app.schemas import OrderCreate, OrderDecision, OrderRead, OrderStatusUpdate


router = APIRouter(prefix="/api/orders", tags=["orders"])


def load_order(db: DatabaseSession, order_id: UUID) -> Order:
    order = db.scalar(
        select(Order)
        .options(joinedload(Order.listing), joinedload(Order.buyer), joinedload(Order.farmer))
        .where(Order.id == order_id)
    )
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    db: DatabaseSession,
    buyer: Annotated[CurrentUser, Depends(require_roles(Role.BUYER))],
) -> Order:
    listing = db.get(Listing, payload.listing_id)
    if listing is None or not listing.is_active or listing.order_deadline < date.today():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing is not available")
    if listing.farmer_id == buyer.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot order your own listing")
    available = listing.quantity_tonnes - listing.reserved_tonnes
    if payload.quantity_tonnes > available:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Requested quantity exceeds available stock")
    if payload.delivery_date < date.today():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Delivery date cannot be in the past")

    order = Order(
        listing_id=listing.id,
        buyer_id=buyer.id,
        farmer_id=listing.farmer_id,
        quantity_tonnes=payload.quantity_tonnes,
        unit_price_dzd_per_kg=listing.price_dzd_per_kg,
        delivery_date=payload.delivery_date,
        delivery_wilaya_code=payload.delivery_wilaya_code,
        delivery_address=payload.delivery_address.strip(),
    )
    db.add(order)
    db.commit()
    return load_order(db, order.id)


@router.get("", response_model=list[OrderRead])
def list_my_orders(
    db: DatabaseSession,
    user: Annotated[CurrentUser, Depends(require_roles(Role.BUYER, Role.FARMER))],
) -> list[Order]:
    owner_column = Order.buyer_id if user.role == Role.BUYER else Order.farmer_id
    orders = db.scalars(
        select(Order)
        .options(joinedload(Order.listing), joinedload(Order.buyer), joinedload(Order.farmer))
        .where(owner_column == user.id)
        .order_by(Order.created_at.desc())
    ).unique().all()
    return list(orders)


@router.patch("/{order_id}/decision", response_model=OrderRead)
def decide_order(
    order_id: UUID,
    payload: OrderDecision,
    db: DatabaseSession,
    farmer: Annotated[CurrentUser, Depends(require_roles(Role.FARMER))],
) -> Order:
    order = load_order(db, order_id)
    if order.farmer_id != farmer.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only decide on your own incoming orders")
    if order.status != OrderStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only pending orders can be decided")

    changed = db.execute(
        update(Order)
        .where(Order.id == order.id, Order.status == OrderStatus.PENDING)
        .values(status=payload.status, decision_note=payload.decision_note)
    )
    if changed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order has already been decided")

    if payload.status == OrderStatus.ACCEPTED:
        stock_change = db.execute(
            update(Listing)
            .where(
                Listing.id == order.listing_id,
                Listing.is_active.is_(True),
                Listing.quantity_tonnes - Listing.reserved_tonnes >= order.quantity_tonnes,
            )
            .values(reserved_tonnes=Listing.reserved_tonnes + order.quantity_tonnes)
        )
        if stock_change.rowcount != 1:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="There is not enough stock to accept this order")
    db.commit()
    return load_order(db, order.id)


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(
    order_id: UUID,
    payload: OrderStatusUpdate,
    db: DatabaseSession,
    user: Annotated[CurrentUser, Depends(require_roles(Role.BUYER, Role.FARMER))],
) -> Order:
    order = load_order(db, order_id)
    if payload.status == OrderStatus.CANCELLED:
        if order.buyer_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the buyer can cancel this order")
        if order.status != OrderStatus.PENDING:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only pending orders can be cancelled")
    else:
        if order.farmer_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the farmer can complete this order")
        if order.status != OrderStatus.ACCEPTED:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only accepted orders can be completed")

    if payload.status == OrderStatus.COMPLETED:
        sold = db.execute(
            update(Listing)
            .where(
                Listing.id == order.listing_id,
                Listing.reserved_tonnes >= order.quantity_tonnes,
                Listing.quantity_tonnes >= order.quantity_tonnes,
            )
            .values(
                quantity_tonnes=Listing.quantity_tonnes - order.quantity_tonnes,
                reserved_tonnes=Listing.reserved_tonnes - order.quantity_tonnes,
            )
        )
        if sold.rowcount != 1:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Listing stock no longer matches this order")

    changed = db.execute(
        update(Order)
        .where(Order.id == order.id, Order.status == order.status)
        .values(status=payload.status)
    )
    if changed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order status changed; reload and try again")
    db.commit()
    return load_order(db, order.id)
